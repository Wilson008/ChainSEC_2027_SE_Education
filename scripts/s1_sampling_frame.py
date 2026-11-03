"""S1/S3 exploratory pilot: build an AI-agnostic sampling frame of SE course repositories
and probe each sampled repo for repository-observable artifacts.

Reads GITHUB_TOKEN from the environment (never stored). Writes CSV/JSON under data/.
"""
import csv, json, os, random, re, sys, time, urllib.parse, urllib.request

TOKEN = os.environ["GITHUB_TOKEN"]
OUT = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(OUT, exist_ok=True)
random.seed(2027)

QUERIES = [
    "software engineering course in:name,description,readme",
    "software testing course lecture in:name,description,readme",
    "software architecture course lecture in:name,description,readme",
    "software design modeling course in:name,description,readme",
    "software engineering capstone course in:name,description,readme",
    "software engineering syllabus assignments in:readme",
    "software project course student teams in:description,readme",
    "AI-assisted software engineering course in:name,description,readme",
]
COURSE_RE = re.compile(r"(course|lecture|syllabus|semester|university|student|teaching|exercise)", re.I)


def api(path, params=None, raw=False):
    url = "https://api.github.com" + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    for attempt in range(4):
        req = urllib.request.Request(url, headers={
            "Authorization": "Bearer " + TOKEN,
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                body = r.read()
                return (r.headers, body) if raw else json.loads(body)
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                time.sleep(20 * (attempt + 1)); continue
            if e.code in (404, 409, 422, 451):
                return (None, None) if raw else None
            raise
        except Exception:
            time.sleep(3)
    return (None, None) if raw else None


def frame():
    seen = {}
    for q in QUERIES:
        for page in (1, 2, 3):
            res = api("/search/repositories", {"q": q + " fork:false", "per_page": 100, "page": page, "sort": "updated"})
            time.sleep(2.2)
            if not res:
                break
            for it in res.get("items", []):
                seen.setdefault(it["full_name"], it)
    return seen


def commit_count(repo, since, until):
    h, _ = api(f"/repos/{repo}/commits", {"since": since, "until": until, "per_page": 1}, raw=True)
    if h is None:
        return None
    link = h.get("Link", "")
    m = re.search(r'[?&]page=(\d+)>; rel="last"', link)
    if m:
        return int(m.group(1))
    _, body = api(f"/repos/{repo}/commits", {"since": since, "until": until, "per_page": 1}, raw=True)
    return len(json.loads(body)) if body else 0


FILE_PATTERNS = {
    "assignment": re.compile(r"(assignment|homework|exercise|lab|task|project)", re.I),
    "rubric": re.compile(r"(rubric|grading|marking|criteria)", re.I),
    "syllabus": re.compile(r"(syllabus|schedule|outline)", re.I),
    "lecture": re.compile(r"(lecture|slides|week\d|lesson)", re.I),
    "ai_agent_cfg": re.compile(r"(^|/)(AGENTS\.md|CLAUDE\.md|\.cursorrules|\.cursor/|copilot-instructions\.md|GEMINI\.md)", re.I),
    "ai_policy": re.compile(r"(ai[-_ ]?policy|genai|generative|chatgpt|copilot|llm)", re.I),
}


def probe(repo, branch):
    tree = api(f"/repos/{repo}/git/trees/{branch}", {"recursive": "1"})
    paths = [t["path"] for t in (tree or {}).get("tree", []) if t["type"] == "blob"]
    row = {"n_files": len(paths), "truncated": bool((tree or {}).get("truncated"))}
    for k, rx in FILE_PATTERNS.items():
        row[k] = sum(1 for p in paths if rx.search(p))
    return row


def main():
    cand = frame()
    rows = []
    for name, it in cand.items():
        text = " ".join(filter(None, [it.get("name"), it.get("description")]))
        rows.append({
            "repo": name, "owner_type": it["owner"]["type"], "created": it["created_at"][:10],
            "pushed": it["pushed_at"][:10], "stars": it["stargazers_count"], "archived": it["archived"],
            "lang": it.get("language"), "desc": (it.get("description") or "")[:120],
            "course_signal": bool(COURSE_RE.search(text)), "branch": it["default_branch"]})
    with open(os.path.join(OUT, "frame_candidates.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
    print("candidates:", len(rows), "with course signal:", sum(r["course_signal"] for r in rows))

    pool = [r for r in rows if r["course_signal"] and not r["archived"]]
    sample = random.sample(pool, min(60, len(pool)))
    out = []
    for r in sample:
        p = probe(r["repo"], r["branch"])
        per_year = {}
        for y in range(2021, 2027):
            per_year[f"c{y}"] = commit_count(r["repo"], f"{y}-01-01T00:00:00Z", f"{y}-12-31T23:59:59Z")
        out.append({**r, **p, **per_year})
        print(r["repo"], p["n_files"], flush=True)
    with open(os.path.join(OUT, "pilot_probe.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, out[0].keys()); w.writeheader(); w.writerows(out)


if __name__ == "__main__":
    main()
