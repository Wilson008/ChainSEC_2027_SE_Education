"""Print, for each agent-attributed commit in logs/spot_check.md, the signal-bearing parts of the full message
(trailers, marker lines, author/committer identity class). Clones are deleted afterwards. For manual review only."""
import csv, os, re
from common import *
import s3_analyze as S

rows = []
for line in open(os.path.join(LOGS, "spot_check.md"), encoding="utf-8"):
    m = re.match(r"\| (R\d{4}) \| ([0-9a-f]{8}) \| ([a-z_,]+) \|", line)
    if m and "coauthor" in m.group(3) or (m and "message_marker" in m.group(3)) or (m and "bot_account" in m.group(3)):
        rows.append(m.groups())
rows = rows[:20]
idmap = {r["repo_id"]: r["repo"] for r in csv.DictReader(open(os.path.join(PRIVATE, "id_map.csv"), encoding="utf-8"))}
for rid in sorted({r[0] for r in rows}):
    d = os.path.join(CLONES, rid + ".git")
    S.rm_tree(d)
    S.git(CLONES, "clone", "--bare", "--filter=blob:none", "--no-tags", "--quiet", f"https://github.com/{idmap[rid]}.git", d)
    for r_, h, sig in [x for x in rows if x[0] == rid]:
        full, _ = S.sgit(d, "rev-parse", h)
        msg, _ = S.sgit(d, "show", "-s", "--format=%an%x1f%ae%x1f%cn%x1f%ce%x1f%B", full.strip())
        an, ae, cn, ce, body = msg.split("\x1f", 4)
        print(f"=== {rid} {h} [{sig}]")
        print(f"author={an} <{ae}> | committer={cn} <{ce}>")
        keep = [l for l in body.splitlines() if re.search(r"co-authored-by|generated|claude|copilot|cursor|codex|gemini|devin|aider|windsurf|cline|jules|openai|anthropic|\U0001F916", l, re.I)]
        print("signal lines:", keep[:6])
        print("first line:", body.strip().splitlines()[0][:100] if body.strip() else "")
    S.rm_tree(d)
