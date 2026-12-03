"""Aggregate-only inspection of the repository that contributes most agent-attributed additions."""
import csv, os, statistics as st
from collections import Counter
from common import *

rd = lambda p: list(csv.DictReader(open(os.path.join(DATA, p), encoding="utf-8")))
adds = rd("dep_additions_enriched.csv")
agent = [a for a in adds if a["agent_attributed"] == "1" and a["dependency_bot"] == "0" and a["is_initial_manifest"] == "0"]
top = Counter(a["repo_id"] for a in agent).most_common(1)[0][0]
A = [a for a in agent if a["repo_id"] == top]
print("additions (agent, non-initial) in that repo:", len(A))
bycommit = Counter(a["commit_hash"] for a in A)
sizes = sorted(bycommit.values(), reverse=True)
print("commits:", len(bycommit), "| additions per commit: max", sizes[0], "median", st.median(sizes), "top5", sizes[:5], "| commits with 1 addition:", sum(1 for s in sizes if s == 1))
print("ecosystem:", Counter(a["ecosystem"] for a in A))
print("manifest kind:", Counter(a["manifest_kind"] for a in A))
print("dep_type:", Counter(a["dep_type"] for a in A))
print("pin class:", Counter(a["pin_class"] for a in A))
print("lockfile present:", Counter(a["lockfile_present_after_commit"] for a in A))
print("dates:", min(a["commit_date"] for a in A), "to", max(a["commit_date"] for a in A), "| distinct dates", len({a["commit_date"] for a in A}))
# pip-freeze-like test: share of additions in the largest commit that are exact pins, and presence of well-known transitive packages
TRANS = {"certifi", "urllib3", "idna", "charset-normalizer", "requests", "six", "typing-extensions", "packaging", "pyyaml", "markupsafe", "setuptools", "wheel", "pip", "attrs", "sniffio", "anyio", "h11", "httpcore", "pydantic-core", "annotated-types"}
big = max(bycommit, key=bycommit.get)
B = [a for a in A if a["commit_hash"] == big]
print("largest commit:", len(B), "additions; exact", sum(1 for a in B if a["pin_class"] == "exact"), "| ecosystem", Counter(a["ecosystem"] for a in B), "| manifest kind", Counter(a["manifest_kind"] for a in B))
print("additions in the repo that match a short list of common transitive PyPI packages:", sum(1 for a in A if a["ecosystem"] == "pypi" and a["package_name"] in TRANS))
# repo-level facts
repos = {r["repo_id"]: r for r in rd("repos_raw.csv")}
r = repos[top]
print("repo: commits", r["n_commits"], "authors", r["n_authors"], "agent commits", r["n_agent_commits"],
      "| coauthor", r["n_agent_coauthor"], "account", r["n_agent_account"], "marker", r["n_agent_marker"], "| config types", r["config_types"])
print("label:", {x["repo_id"]: x["label"] for x in rd("labels.csv")}[top])
mc = [m for m in rd("manifest_commits.csv") if m["repo_id"] == top]
print("manifest-touching commits:", len(mc), "| agent-attributed among them", sum(1 for m in mc if m["agent_attributed"] == "1"), "| initial-only", sum(1 for m in mc if m["initial_only"] == "1"))
init = [a for a in adds if a["repo_id"] == top and a["is_initial_manifest"] == "1"]
print("initial-manifest additions in that repo (excluded from the 210):", len(init))
# were the additions later removed, and registry facts
print("removed before HEAD:", sum(1 for a in A if a["removed_before_head"] == "1"), "| exists in registry:", Counter(a["exists_now"] for a in A))
# share of all agent commits in repo that touch manifests
light = [c for c in rd("commits_light.csv") if c["repo_id"] == top]
print("commits in repo:", len(light), "| agent-attributed:", sum(1 for c in light if c["agent_attributed"] == "1"), "| after config:", sum(1 for c in light if c["has_config_at_commit"] == "1"))
