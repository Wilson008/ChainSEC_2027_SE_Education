"""Turn data/pilot_probe.csv (+ data/course_judgment.csv) into paper/pilot_numbers.tex macros."""
import csv, os

HERE = os.path.dirname(__file__)
D = os.path.join(HERE, "..", "data")
rows = list(csv.DictReader(open(os.path.join(D, "pilot_probe.csv"), encoding="utf-8")))
cand = list(csv.DictReader(open(os.path.join(D, "frame_candidates.csv"), encoding="utf-8")))
judg = {}
se = set()
jp = os.path.join(D, "course_judgment.csv")
if os.path.exists(jp):
    jr = list(csv.DictReader(open(jp, encoding="utf-8")))
    judg = {r["repo"]: r["is_course"].strip() == "1" for r in jr}
    se = {r["repo"] for r in jr if r["se"].strip() == "1"}

def n(pred): return sum(1 for r in rows if pred(r))
def yrs(r): return [int(r[f"c{y}"] or 0) for y in range(2021, 2027)]

out = {
    "nCand": len(cand),
    "nCourse": sum(1 for r in cand if r["course_signal"] == "True"),
    "nProbed": len(rows),
    "nIsCourse": sum(1 for r in rows if judg.get(r["repo"])),
    "nSE": len(se),
    "nCreated2026": sum(1 for r in cand if r["created"].startswith("2026")),
    "nPre2026": n(lambda r: sum(yrs(r)[:5]) > 0),
    "nAssign": n(lambda r: int(r["assignment"]) > 0),
    "nRubric": n(lambda r: int(r["rubric"]) > 0),
    "nSyllabus": n(lambda r: int(r["syllabus"]) > 0),
    "nMultiYear": n(lambda r: sum(1 for c in yrs(r) if c > 0) >= 3),
    "nSpan": n(lambda r: sum(yrs(r)[:2]) > 0 and sum(yrs(r)[4:]) > 0),
    "nAgentCfg": n(lambda r: int(r["ai_agent_cfg"]) > 0),
    "nAiPolicy": n(lambda r: int(r["ai_policy"]) > 0),
}
with open(os.path.join(HERE, "..", "paper", "pilot_numbers.tex"), "w") as f:
    for k, v in out.items():
        f.write("\\expandafter\\def\\csname pilot@%s\\endcsname{%s}\n" % (k, v))
print(out)
