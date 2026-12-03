#!/usr/bin/env bash
# End-to-end run of the pilot. Needs: git, Python 3.11+ with PyYAML, a read-only GitHub token in ~/.gh_token_msr.
# Step 3 (labeling, s2_label_prep.py + manual labels in private/labels_part*.txt) is done by hand between s1 and s2_merge_labels.
set -euo pipefail
cd "$(dirname "$0")"
python -X utf8 s1_prescreen.py          # input filter + API pre-screen (no cloning)
python -X utf8 s2_label_prep.py         # README heads for labeling -> private/label_input.jsonl
# ... label repos into private/labels_part*.txt (id|label|reason) ...
python -X utf8 s2_merge_labels.py       # data/labels.csv + private/sample_ids.csv (seed 42, cap 300)
python -X utf8 s3_analyze.py            # bare blobless clones, one at a time per worker (max 5), deleted after use
python -X utf8 s4_registry.py           # PyPI / npm checks, cached, <= 5 requests/s
python -X utf8 s5_summary.py            # data/repos.csv and summary.md
