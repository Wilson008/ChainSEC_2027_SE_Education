"""Steps 1-2: merge candidate lists, apply the input filter, then pre-screen via the GitHub API (no cloning)."""
import csv, json, os, re
from concurrent.futures import ThreadPoolExecutor
from common import *

def load(p):
    return list(csv.DictReader(open(os.path.join(PROJECT, "data", p), encoding="utf-8")))

union = {}
for r in load("frame_candidates.csv") + load("frame2_candidates.csv"):
    union.setdefault(r["repo"], r)
funnel = {"union_unique": len(union)}
pool = [r for r in union.values() if r["course_signal"] == "True" and r["archived"] != "True"]
funnel["course_keyword_not_archived"] = len(pool)
pool = [r for r in pool if r["pushed"] >= "2025-01-01"]
funnel["pushed_since_2025"] = len(pool)
pool.sort(key=lambda r: r["repo"].lower())
ids = {r["repo"]: f"R{i + 1:04d}" for i, r in enumerate(pool)}
with open(os.path.join(PRIVATE, "id_map.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["repo_id", "repo", "url"])
    for r in pool:
        w.writerow([ids[r["repo"]], r["repo"], "https://github.com/" + r["repo"]])


def screen(r):
    name = r["repo"]
    meta = gh(f"/repos/{name}")
    row = {"repo_id": ids[name], "repo": name, "ok": bool(meta)}
    if not meta:
        row["reason"] = "repo_unavailable"; return row
    row.update(fork=meta["fork"], archived=meta["archived"], private=meta["private"], size_kb=meta["size"],
               owner_type=r["owner_type"], created=r["created"], pushed=meta["pushed_at"][:10], branch=meta["default_branch"])
    if meta["fork"] or meta["archived"] or meta["private"]:
        row["reason"] = "fork_archived_or_private"; return row
    tree = gh(f"/repos/{name}/git/trees/{meta['default_branch']}", {"recursive": "1"})
    paths = [t["path"] for t in (tree or {}).get("tree", []) if t["type"] == "blob"]
    man = [p for p in paths if is_manifest(p)]
    row.update(tree_truncated=bool((tree or {}).get("truncated")), n_manifests=len(man),
               manifest_kinds=";".join(sorted({os.path.basename(p) if not p.startswith("requirements") else "requirements.txt" for p in man})))
    h, body = gh(f"/repos/{name}/commits", {"per_page": 1}, raw=True)
    if h is None:
        row["n_commits"] = 0
    else:
        m = re.search(r'[?&]page=(\d+)>; rel="last"', h.get("Link", ""))
        row["n_commits"] = int(m.group(1)) if m else len(json.loads(body))
    if not man:
        row["reason"] = "no_manifest"
    elif row["n_commits"] < 10:
        row["reason"] = "commits_lt_10"
    elif meta["size"] > 300 * 1024:
        row["reason"] = "size_gt_300MB"
    else:
        row["reason"] = "pass"
    return row

with ThreadPoolExecutor(4) as ex:
    rows = list(ex.map(screen, pool))

with open(os.path.join(PRIVATE, "prescreen.csv"), "w", newline="", encoding="utf-8") as f:
    keys = sorted({k for r in rows for k in r})
    w = csv.DictWriter(f, keys); w.writeheader(); w.writerows(rows)

c = {}
for r in rows:
    c[r.get("reason", "?")] = c.get(r.get("reason", "?"), 0) + 1
funnel["prescreen_reasons"] = c
# sequential funnel: manifest -> commits>=10 -> size<=300MB (counted in the order the user specified)
ok = [r for r in rows if r.get("reason") not in ("repo_unavailable", "fork_archived_or_private")]
funnel["after_fork_archived_private_filter"] = len(ok)
m1 = [r for r in ok if r.get("n_manifests", 0) > 0]
funnel["with_python_or_npm_manifest"] = len(m1)
m2 = [r for r in m1 if r["n_commits"] >= 10]
funnel["and_commits_ge_10"] = len(m2)
m3 = [r for r in m2 if r["size_kb"] <= 300 * 1024]
funnel["and_size_le_300MB"] = len(m3)
funnel["tree_truncated_among_final"] = sum(1 for r in m3 if r.get("tree_truncated"))
json.dump(funnel, open(os.path.join(DATA, "funnel_prescreen.json"), "w"), indent=2)
print(json.dumps(funnel, indent=2))
