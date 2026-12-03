import csv, os, collections, random
from common import *
lab = {}
for i in (1, 2, 3, 4):
    for line in open(os.path.join(PRIVATE, f"labels_part{i}.txt"), encoding="utf-8"):
        line = line.strip()
        if line:
            rid, label, reason = line.split("|", 2)
            lab[rid] = (label, reason)
ids = [r["repo_id"] for r in map(__import__("json").loads, open(os.path.join(PRIVATE, "label_input.jsonl"), encoding="utf-8"))]
missing = [i for i in ids if i not in lab]
print("labeled", len(lab), "of", len(ids), "missing", missing)
with open(os.path.join(DATA, "labels.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["repo_id", "label", "reason"])
    for i in ids:
        w.writerow([i, *lab.get(i, ("unclear", "not labeled"))])
c = collections.Counter(v[0] for v in lab.values())
print(c)
pool = sorted(i for i in ids if lab.get(i, ("unclear",))[0] in ("student_project", "unclear"))
random.seed(42)
sample = random.sample(pool, min(300, len(pool)))
print("student_project + unclear:", len(pool), "-> sample", len(sample))
with open(os.path.join(PRIVATE, "sample_ids.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["repo_id", "label"])
    for i in sorted(sample):
        w.writerow([i, lab[i][0]])
