"""Pilot 2: revised sampling frame sliced by repository creation year (2018-2026), then a stratified
probe of Legacy-candidate (created before Nov 2022) and New-candidate repositories.

Token is read from ~/.gh_token_msr (never printed or stored in the project)."""
import csv, json, os, random, re, time, urllib.parse, urllib.request

TOKEN = open(os.path.expanduser("~/.gh_token_msr"), encoding="utf-8").read().strip()
OUT = os.path.join(os.path.dirname(__file__), "..", "data")
random.seed(2028)

TERMS = [
    "software engineering course",
    "software testing course",
    "software architecture course",
    "software design modeling course",
    "software engineering capstone course",
    "software engineering lecture assignments syllabus",
]
COURSE_RE = re.compile(r"(course|lecture|syllabus|semester|university|student|teaching|exercise)", re.I)
SE_RE = re.compile(r"(software engineering|software testing|software architecture|software design|capstone|\bSE\b|\bSWE\b)", re.I)


def api(path, params=None, raw=False):
    url = "https://api.github.com" + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    for attempt in range(4):
        req = urllib.request.Request(url, headers={
            "Authorization": "Bearer " + TOKEN, "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                body = r.read()
                return (r.headers, body) if raw else json.loads(body)
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                time.sleep(25 * (attempt + 1)); continue
            if e.code in (404, 409, 422, 451):
                return (None, None) if raw else None
            raise
        except Exception:
            time.sleep(3)
    return (None, None) if raw else None


def frame():
    seen = {}
    for y in range(2018, 2027):
        for term in TERMS:
            for page in (1, 2):
                q = f"{term} in:name,description,readme created:{y}-01-01..{y}-12-31 fork:false"
                res = api("/search/repositories", {"q": q, "per_page": 100, "page": page})
                time.sleep(2.2)
                if not res:
                    break
                for it in res.get("items", []):
                    seen.setdefault(it["full_name"], it)
                if len(res.get("items", [])) < 100:
                    break
        print("year", y, "candidates so far", len(seen), flush=True)
    return seen


def commit_count(repo, since, until):
    h, body = api(f"/repos/{repo}/commits", {"since": since, "until": until, "per_page": 1}, raw=True)
    if h is None:
        return None
    m = re.search(r'[?&]page=(\d+)>; rel="last"', h.get("Link", ""))
    return int(m.group(1)) if m else len(json.loads(body))


PAT = {
    "assignment": re.compile(r"(assignment|homework|exercise|lab|task|project)", re.I),
    "rubric": re.compile(r"(rubric|grading|marking|criteria)", re.I),
    "syllabus": re.compile(r"(syllabus|schedule|outline)", re.I),
    "ai_agent_cfg": re.compile(r"(^|/)(AGENTS\.md|CLAUDE\.md|\.cursorrules|\.cursor/|copilot-instructions\.md|GEMINI\.md)", re.I),
    "ai_policy": re.compile(r"(ai[-_ ]?policy|genai|generative|chatgpt|copilot|llm)", re.I),
}


def probe(repo, branch):
    tree = api(f"/repos/{repo}/git/trees/{branch}", {"recursive": "1"})
    paths = [t["path"] for t in (tree or {}).get("tree", []) if t["type"] == "blob"]
    row = {"n_files": len(paths)}
    for k, rx in PAT.items():
        row[k] = sum(1 for p in paths if rx.search(p))
    return row


def main():
    cand = frame()
    rows = []
    for name, it in cand.items():
        text = " ".join(filter(None, [it.get("name"), it.get("description")]))
        rows.append({"repo": name, "owner_type": it["owner"]["type"], "created": it["created_at"][:10],
                     "pushed": it["pushed_at"][:10], "stars": it["stargazers_count"], "archived": it["archived"],
                     "desc": (it.get("description") or "")[:140], "course_signal": bool(COURSE_RE.search(text)),
                     "se_signal": bool(SE_RE.search(text)), "branch": it["default_branch"]})
    with open(os.path.join(OUT, "frame2_candidates.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
    print("candidates", len(rows), flush=True)

    pool = [r for r in rows if r["course_signal"] and not r["archived"]]
    legacy = [r for r in pool if r["created"] < "2022-11-01"]
    new = [r for r in pool if r["created"] >= "2022-11-01"]
    sample = random.sample(legacy, min(60, len(legacy))) + random.sample(new, min(30, len(new)))
    out = []
    for r in sample:
        p = probe(r["repo"], r["branch"])
        years = {f"c{y}": commit_count(r["repo"], f"{y}-01-01T00:00:00Z", f"{y}-12-31T23:59:59Z") for y in range(2021, 2027)}
        r["stratum"] = "legacy" if r["created"] < "2022-11-01" else "new"
        out.append({**r, **p, **years})
        print(r["repo"], r["stratum"], flush=True)
    with open(os.path.join(OUT, "pilot2_probe.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, out[0].keys()); w.writeheader(); w.writerows(out)
    print("done", len(out))


if __name__ == "__main__":
    main()
