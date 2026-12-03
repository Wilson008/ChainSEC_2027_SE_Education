"""Print a compact batch of label inputs for manual (model-in-the-loop) labeling. Usage: show_batch.py START END"""
import json, os, sys
from common import *

rows = [json.loads(l) for l in open(os.path.join(PRIVATE, "label_input.jsonl"), encoding="utf-8")]
a, b = int(sys.argv[1]), int(sys.argv[2])
for r in rows[a:b]:
    d = r["desc"][:110]
    rd = r["readme"][:300]
    print(f"{r['repo_id']}|{r['owner_type'][:1]}|{d}|{rd}")
