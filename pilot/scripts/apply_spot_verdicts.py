"""Rewrite the agent-attributed section of logs/spot_check.md with TP/FP verdicts and update summary.md section 7."""
import os, re
from common import *

p = os.path.join(LOGS, "spot_check.md")
t = open(p, encoding="utf-8").read()
head, rest = t.split("## Agent-attributed", 1)
agent_block, other = rest.split("## Not attributed", 1)
rows = re.findall(r"\| (R\d{4}) \| ([0-9a-f]{8}) \| ([a-z_,]+) \|", agent_block)
assert len(rows) == 20, len(rows)
session = {"1a55d375", "076de713", "6e91a2e3", "f1f89ead", "0e24639b", "c4d6f4f2", "583a2f02", "351c0acb", "ed7de653", "3d547e32", "ff1af623"}
merge = {"e3adf9ce", "91e10893"}
out = ["# Spot check", "", "Full messages and trailers of the 20 agent-attributed commits were read (names, addresses, and message text are not reproduced here).", "",
       "**False positives in the agent-attributed sample: 0 of 20.**", "",
       "## Agent-attributed (20 commits)", "", "| repo | commit | matched signal | verdict | reason |", "|---|---|---|---|---|"]
for rid, h, sig in rows:
    if h in merge:
        v, why = "TP", "trailer names Claude with an Anthropic address; the commit is a merge, so it is a weak case for an agent-authored change"
    else:
        v, why = "TP", "Co-Authored-By trailer names Claude with an Anthropic address"
        if h in session:
            why += " and a Claude session link"
        if rid == "R1008":
            why += "; author and committer identity is the Claude account itself"
    out.append(f"| {rid} | {h} | {sig} | {v} | {why} |")
out += ["", "## Not attributed" + other.rstrip("\n"), ""]
open(p, "w", encoding="utf-8").write("\n".join(out))

sp = os.path.join(ROOT, "summary.md")
s = open(sp, encoding="utf-8").read()
s = re.sub(r"False positives in the agent-attributed sample: \*\*pending manual review\*\*.*", "False positives in the agent-attributed sample: **0 of 20** (full messages and trailers read; 2 of the 20 are merge commits whose message carries a genuine Claude trailer, see `logs/spot_check.md`). The sample is not random across repositories and covers only 6 repositories, so it says nothing about false negatives (the non-attributed sample was not reviewed).", s)
open(sp, "w", encoding="utf-8").write(s)
print("ok")
