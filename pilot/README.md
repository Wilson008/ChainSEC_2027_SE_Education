# ChainSEC pilot: dependencies in public GitHub repositories matching course keywords

Descriptive pilot for a talk proposal. Results are in [`summary.md`](summary.md) (aggregate numbers only, pseudonymous IDs such as `R0017`).

## What is published here

* `scripts/`: the full pipeline (`run_all.sh` lists the order), `config/agent_patterns.yaml` (agent-trace patterns), `data/funnel_prescreen.json` (selection funnel), `logs/s*_run.log` (run logs).

## What is deliberately not published

The repositories were found by keyword search and may belong to individual students. To avoid re-identifying them, these files stay local:

* `private/` (ID-to-URL map, pre-screen table, labeling inputs),
* per-repository and per-commit tables in `data/*.csv` (repository stats, labels, dependency additions, commit flags),
* `logs/spot_check.md` and the registry cache.

The pseudonymous IDs are assigned deterministically from the candidate lists, so publishing per-repository tables next to those lists would undo the pseudonymization. The candidate lists of the second search (`data/frame2_candidates.csv` at the project root) are not committed for the same reason.

## Reproducing

Needs `git`, Python 3.11+ with PyYAML, and a read-only GitHub token in `~/.gh_token_msr`. Repository code is only parsed as text, never executed; clones are bare, blobless, and deleted after use.
