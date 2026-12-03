"""Step 3 (input for labeling): fetch description and README head (~50 lines) for repos that passed the pre-screen."""
import csv, json, os, re
from concurrent.futures import ThreadPoolExecutor
from common import *


def project_csv(name):
    return os.path.join(PROJECT, "data", name)


desc = {}
for p in ("frame_candidates.csv", "frame2_candidates.csv"):
    for r in csv.DictReader(open(project_csv(p), encoding="utf-8")):
        desc.setdefault(r["repo"], r["desc"])
rows = [r for r in csv.DictReader(open(os.path.join(PRIVATE, "prescreen.csv"), encoding="utf-8")) if r.get("reason") == "pass"]


def readme(r):
    h, body = gh(f"/repos/{r['repo']}/readme", raw=True, accept="application/vnd.github.raw")
    txt = body.decode("utf-8", "replace") if body else ""
    lines = txt.splitlines()[:50]
    txt = "\n".join(lines)
    txt = re.sub(r"!\[[^\]]*\]\([^)]*\)|<img[^>]*>|\[!\[[^\]]*\]\([^)]*\)\]\([^)]*\)", " ", txt)   # images and badges
    txt = re.sub(r"https?://\S+", "<url>", txt)
    txt = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "<email>", txt)
    txt = re.sub(r"\s+", " ", txt).strip()
    return {"repo_id": r["repo_id"], "desc": desc.get(r["repo"], "")[:200], "readme": txt[:700], "owner_type": r["owner_type"]}


with ThreadPoolExecutor(4) as ex:
    out = list(ex.map(readme, rows))
with open(os.path.join(PRIVATE, "label_input.jsonl"), "w", encoding="utf-8") as f:
    for o in out:
        f.write(json.dumps(o, ensure_ascii=False) + "\n")
print("label input written for", len(out), "repos")
