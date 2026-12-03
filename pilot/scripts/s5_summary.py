"""Step 6: aggregate tables and write pilot/summary.md. Descriptive only; no tests; no repo names or usernames."""
import csv, json, os, statistics as st
from collections import Counter, defaultdict
from common import *


def rd(p):
    return list(csv.DictReader(open(p, encoding="utf-8")))


def pct(a, b):
    return f"{a} of {b} ({100 * a / b:.0f}%)" if b else "0 of 0 (n/a)"


def small(n):
    return " (n<10)" if 0 < n < 10 else ""


labels = {r["repo_id"]: r["label"] for r in rd(os.path.join(DATA, "labels.csv"))}
sample = rd(os.path.join(PRIVATE, "sample_ids.csv"))
repos = rd(os.path.join(DATA, "repos_raw.csv"))
for r in repos:
    r["label"] = labels.get(r["repo_id"], "unclear")
adds = rd(os.path.join(DATA, "dep_additions_enriched.csv")) if os.path.exists(os.path.join(DATA, "dep_additions_enriched.csv")) else rd(os.path.join(DATA, "dep_additions.csv"))
mcs = rd(os.path.join(DATA, "manifest_commits.csv"))
light = rd(os.path.join(DATA, "commits_light.csv"))
funnel = json.load(open(os.path.join(DATA, "funnel_prescreen.json")))
failed = rd(os.path.join(DATA, "repos_failed.csv")) if os.path.exists(os.path.join(DATA, "repos_failed.csv")) else []

# repos.csv (no names): repo_id, course/year (not available), label, stats
with open(os.path.join(DATA, "repos.csv"), "w", newline="", encoding="utf-8") as f:
    keys = ["repo_id", "course", "year", "label", "n_commits", "n_authors", "has_agent_config", "n_agent_commits", "ecosystems",
            "first_commit", "last_commit", "config_types", "first_config_date", "n_dependency_bot_commits", "n_manifest_commits", "n_additions"]
    w = csv.DictWriter(f, keys); w.writeheader()
    for r in repos:
        w.writerow({**{k: r.get(k, "") for k in keys}, "course": "", "year": ""})

label_of = {r["repo_id"]: r["label"] for r in repos}
for a in adds:
    a["label"] = label_of.get(a["repo_id"], "unclear")
cat = lambda a: "dependency_bot" if a["dependency_bot"] == "1" else ("agent" if a["agent_attributed"] == "1" else "not_attributed")
ccat = lambda c: "dependency_bot" if c["dependency_bot"] == "1" else ("agent" if c["agent_attributed"] == "1" else "not_attributed")

L = []
P = L.append
P("# Pilot summary: dependencies in public GitHub repositories matching course keywords\n")
analyzed = len(repos)
n_agent_manifest = sum(1 for m in mcs if m["agent_attributed"] == "1" and m["initial_only"] == "0")
if analyzed < 20 or n_agent_manifest < 10:
    P(f"> **Data too thin for comparison.** {analyzed} repositories were analyzable and {n_agent_manifest} agent-attributed commits touch manifests (excluding initial manifests). Only counts are reported; no comparison should be drawn.\n")
_pa = Counter(a["repo_id"] for a in adds if cat(a) == "agent" and a["is_initial_manifest"] == "0")
if _pa:
    P(f"> **Concentration warning.** {sum(_pa.values())} agent-attributed additions (initial manifests excluded) come from only {len(_pa)} repositories, and a single repository contributes {pct(_pa.most_common(1)[0][1], sum(_pa.values()))}. The agent-attributed rows are therefore driven by one repository; a table without it is given in section 3.\n")
P("All agent numbers are **lower bounds** (under-detection of agent use). The population is called *public GitHub repositories matching course keywords*, not student projects. Descriptive only, no significance tests.\n")

P("## 1. Dataset\n")
P("Selection funnel (each step counts repositories):\n")
P("| Step | Repositories |\n|---|---|")
P(f"| Candidates from the two pilot frames (union, unique) | {funnel['union_unique']} |")
P(f"| With a course keyword, not archived | {funnel['course_keyword_not_archived']} |")
P(f"| Pushed since 2025-01-01 | {funnel['pushed_since_2025']} |")
P(f"| After removing forks, archived, private or unavailable | {funnel['after_fork_archived_private_filter']} |")
P(f"| With a Python or npm manifest | {funnel['with_python_or_npm_manifest']} |")
P(f"| and at least 10 commits | {funnel['and_commits_ge_10']} |")
P(f"| and size at most 300 MB (pre-screen result) | {funnel['and_size_le_300MB']} |")
lab_counts = Counter(label_of.get(r["repo_id"]) for r in repos)
all_lab = Counter(r["label"] for r in rd(os.path.join(DATA, "labels.csv")))
P(f"| Labeled (single rater: the model; reasons in `data/labels.csv`) | {sum(all_lab.values())}: " + ", ".join(f"{k} {v}" for k, v in sorted(all_lab.items())) + " |")
P(f"| student_project + unclear, drawn for analysis (all {len(sample)}; fewer than the cap of 300) | {len(sample)} |")
P(f"| Cloned and analyzed | {analyzed} (failed: {len(failed)}) |\n")
eco = Counter(e for r in repos for e in r["ecosystems"].split(";") if e)
dates = sorted(r["first_commit"] for r in repos if r["first_commit"]); dl = sorted(r["last_commit"] for r in repos if r["last_commit"])
P(f"Analyzed repositories with at least one dependency addition by ecosystem: " + ", ".join(f"{k} {v}" for k, v in sorted(eco.items())) + f". Commit dates range from {dates[0] if dates else 'n/a'} to {dl[-1] if dl else 'n/a'}. Median commits per repository: {st.median(int(r['n_commits']) for r in repos) if repos else 'n/a'}; median authors: {st.median(int(r['n_authors']) for r in repos) if repos else 'n/a'}.\n")

P("## 2. Agent traces\n")
tot_c = sum(int(r["n_commits"]) for r in repos)
ag_c = sum(int(r["n_agent_commits"]) for r in repos)
cfg = [r for r in repos if r["has_agent_config"] == "1"]
anyag = [r for r in repos if r["has_agent_config"] == "1" or int(r["n_agent_commits"]) > 0]
P(f"* Repositories with any agent signal: {pct(len(anyag), analyzed)}{small(len(anyag))}.")
P(f"* With an agent config file at any point in history: {pct(len(cfg), analyzed)}{small(len(cfg))}.")
for name, key in (("Co-authored-by trailer", "n_agent_coauthor"), ("agent account as author or committer", "n_agent_account"), ("message marker", "n_agent_marker")):
    k = sum(1 for r in repos if int(r[key]) > 0)
    P(f"* With at least one commit matched by {name}: {pct(k, analyzed)}{small(k)}.")
P(f"* Agent-attributed commits: {pct(ag_c, tot_c)} of all commits (lower bound).")
cfgtypes = Counter(t for r in repos for t in r["config_types"].split(";") if t)
P("* Config file types (repositories): " + (", ".join(f"{k} {v}" for k, v in cfgtypes.most_common()) or "none") + ".")
by_year = defaultdict(lambda: [0, 0])
for c in light:
    y = c["date"][:4]; by_year[y][0] += 1; by_year[y][1] += int(c["agent_attributed"])
P("* Agent-attributed commits by commit year: " + ", ".join(f"{y}: {a}/{t}" for y, (t, a) in sorted(by_year.items()) if y >= "2023") + ".")
P("* Course and year columns were not available in the input list, so no breakdown by course is given.\n")


def table(rows_a, rows_c, title):
    P(f"### {title}\n")
    P("| Category | Commits (all) | Manifest-touching commits | Additions | Additions per 100 commits | exact | range | unpinned | non_registry | lockfile present | non-existent (of checked) | of those fixed later | young at addition (<90 d) | npm with install script | removed before HEAD | median days to removal |")
    P("|" + "---|" * 16)
    for c in ("agent", "not_attributed", "dependency_bot"):
        A = [a for a in rows_a if cat(a) == c and a["is_initial_manifest"] == "0"]
        C = [m for m in rows_c if ccat(m) == c]
        n = len(A)
        tot_commits = sum(1 for m in rows_c if ccat(m) == c)
        manifest_commits = sum(1 for m in rows_c if ccat(m) == c and m["touches_manifest"] == "1")
        pins = Counter(a["pin_class"] for a in A)
        lock = sum(1 for a in A if a["lockfile_present_after_commit"] == "1")
        chk = [a for a in A if a.get("exists_now") in ("true", "false")]
        nonex = [a for a in chk if a["exists_now"] == "false"]
        fixed = sum(1 for a in nonex if a["removed_before_head"] == "1")
        young = [a for a in A if a.get("young_at_addition") in ("0", "1")]
        young_n = sum(1 for a in young if a["young_at_addition"] == "1")
        npm = [a for a in A if a["ecosystem"] == "npm" and a.get("npm_install_script") in ("0", "1")]
        npm_n = sum(1 for a in npm if a["npm_install_script"] == "1")
        rem = [a for a in A if a["removed_before_head"] == "1"]
        days = [int(a["days_until_removed"]) for a in rem if a["days_until_removed"] not in ("", None)]
        per100 = f"{100 * n / tot_commits:.1f}" if tot_commits else "n/a"
        f = lambda k, d: pct(k, d) + small(d)
        P(f"| {c} | {tot_commits} | {manifest_commits} | {n}{small(n)} | {per100} | {f(pins['exact'], n)} | {f(pins['range'], n)} | {f(pins['unpinned'], n)} | {f(pins['non_registry'], n)} | {f(lock, n)} | {f(len(nonex), len(chk))} | {f(fixed, len(nonex))} | {f(young_n, len(young))} | {f(npm_n, len(npm))} | {f(len(rem), n)} | {st.median(days) if days else 'n/a'} |")
    P("")


P("## 3. Dependency additions (initial manifests excluded)\n")
P("Additions per 100 commits uses all commits of that category as the denominator. n<10 cells are flagged.\n")
for title, flt in (("All analyzed repositories", lambda l: True), ("student_project only", lambda l: l == "student_project"), ("unclear only", lambda l: l == "unclear")):
    ra = [a for a in adds if flt(a["label"])]
    rc = [dict(repo_id=c["repo_id"], agent_attributed=c["agent_attributed"], dependency_bot=c["dependency_bot"], touches_manifest=c["touches_manifest"]) for c in light if flt(label_of.get(c["repo_id"], "unclear"))]
    table(ra, rc, title)
_per = Counter(a["repo_id"] for a in adds if cat(a) == "agent" and a["is_initial_manifest"] == "0")
if _per:
    _top = _per.most_common(1)[0][0]
    table([a for a in adds if a["repo_id"] != _top], [dict(repo_id=c["repo_id"], agent_attributed=c["agent_attributed"], dependency_bot=c["dependency_bot"], touches_manifest=c["touches_manifest"]) for c in light if c["repo_id"] != _top],
          "All analyzed repositories except the single repository that contributes most agent-attributed additions (robustness view)")
for c in ("agent", "not_attributed"):
    per = Counter(a["repo_id"] for a in adds if cat(a) == c and a["is_initial_manifest"] == "0")
    tot = sum(per.values())
    top = per.most_common(1)[0][1] if per else 0
    top3 = sum(v for _, v in per.most_common(3))
    P(f"Concentration, {c}: {tot} additions come from {len(per)} repositories; the largest repository contributes {pct(top, tot)} and the three largest {pct(top3, tot)}. Read the rates above with this in mind.\n")
init = [a for a in adds if a["is_initial_manifest"] == "1"]
P(f"Initial-manifest additions (reported separately, template effects): {len(init)}; agent-attributed {sum(1 for a in init if cat(a) == 'agent')}, dependency_bot {sum(1 for a in init if cat(a) == 'dependency_bot')}.\n")

P("## 4. Repositories with an agent config file: before vs. after the file first appeared\n")
cfg_ids = {r["repo_id"] for r in cfg}
ra = [a for a in adds if a["repo_id"] in cfg_ids and a["is_initial_manifest"] == "0" and cat(a) != "dependency_bot"]
for when, flag in (("before config", "0"), ("after config", "1")):
    A = [a for a in ra if a["repo_has_agent_config_at_commit"] == flag]
    commits = sum(1 for c in light if c["repo_id"] in cfg_ids and c["has_config_at_commit"] == flag and c["dependency_bot"] == "0")
    pins = Counter(a["pin_class"] for a in A); n = len(A)
    lock = sum(1 for a in A if a["lockfile_present_after_commit"] == "1")
    P(f"* {when}: {commits} commits, {n} additions{small(n)}" + (f" ({100 * n / commits:.1f} per 100 commits)" if commits else "") + f"; exact {pins['exact']}, range {pins['range']}, unpinned {pins['unpinned']}, non_registry {pins['non_registry']}; lockfile present {pct(lock, n)}.")
P("")

P("## 5. Anonymized illustrative cases\n")
cases = []
nonex = [a for a in adds if a.get("exists_now") == "false" and cat(a) == "agent" and a["is_initial_manifest"] == "0"]
for a in nonex[:2]:
    cases.append(f"A package that does not exist in the {a['ecosystem']} registry today was added in an agent-attributed commit (pin class {a['pin_class']}; fixed later: {'yes, after ' + a['days_until_removed'] + ' days' if a['removed_before_head'] == '1' else 'no'}).")
unp = [a for a in adds if cat(a) == "agent" and a["pin_class"] == "unpinned" and a["dep_type"] == "runtime" and a["lockfile_present_after_commit"] == "0" and a["is_initial_manifest"] == "0"]
for a in unp[:2]:
    cases.append(f"An unpinned runtime {a['ecosystem']} dependency was added by an agent-attributed commit with no lockfile present (removed before HEAD: {'yes' if a['removed_before_head'] == '1' else 'no'}).")
young = [a for a in adds if a.get("young_at_addition") == "1" and a.get("not_yet_published_at_addition") == "0" and cat(a) == "agent"]
for a in young[:1]:
    cases.append(f"A {a['ecosystem']} package that was {a['age_at_addition_days']} days old at addition was added in an agent-attributed commit (pin class {a['pin_class']}).")
agent_adds = [a for a in adds if cat(a) == "agent" and a["is_initial_manifest"] == "0"]
nolock = [a for a in agent_adds if a["lockfile_present_after_commit"] == "0" and a["dep_type"] == "runtime"]
for a in nolock[:1]:
    cases.append(f"A runtime {a['ecosystem']} dependency with pin class {a['pin_class']} was added by an agent-attributed commit while no lockfile was present next to the manifest (removed before HEAD: {'yes' if a['removed_before_head'] == '1' else 'no'}).")
script = [a for a in agent_adds if a.get("npm_install_script") == "1"]
for a in script[:1]:
    cases.append(f"An npm package whose resolved version declares an install script was added by an agent-attributed commit (pin class {a['pin_class']}, dependency type {a['dep_type']}, lockfile present: {'yes' if a['lockfile_present_after_commit'] == '1' else 'no'}).")
churn = [a for a in agent_adds if a["removed_before_head"] == "1"]
for a in churn[:1]:
    cases.append(f"An agent-attributed {a['ecosystem']} addition (pin class {a['pin_class']}) was removed again {a['days_until_removed']} day(s) later, an example of trial and error in the manifest.")
nonex_na = [a for a in adds if a.get("exists_now") == "false" and cat(a) == "not_attributed" and a["is_initial_manifest"] == "0"]
for a in nonex_na[:1]:
    cases.append(f"For comparison, a {a['ecosystem']} package that does not exist in the registry today was added in a commit without agent attribution (pin class {a['pin_class']}; removed later: {'yes, after ' + str(a['days_until_removed']) + ' days' if a['removed_before_head'] == '1' else 'no'}).")
P("\n".join(f"{i + 1}. {c}" for i, c in enumerate(cases)) if cases else "No suitable cases were found in this sample.")
P("")

P("## 6. Threats and caveats\n")
P("* Under-detection: only explicit traces (config files, trailers, bot accounts, markers) are matched; agent use without traces is invisible, and all agent numbers are lower bounds.\n* Template and boilerplate effects: starter templates and course scaffolds inflate initial manifests (reported separately). Course-mandated libraries may drive additions.\n* A non-existent package is not necessarily hallucinated: typos, private or local packages, workspace names, and later removals are all possible. `fixed_later` is a rough indicator only.\n* Registry state is observed today, not at commit time; package age at addition uses first-release dates.\n* Labels (student_project, unclear) come from a single rater reading a README head and description, and are not validated. The population is repositories matching course keywords and may include instructor templates and individual learners.\n* Sample size: the student_project and unclear groups are small; cells with n<10 are flagged.\n* Requirements files that rename or move between files in one commit can be double-counted; renames are treated as delete plus add.\n* Case 4 and the comparison tables are descriptive; no significance tests were run.\n")
P("## 7. Spot-check result\n")
P("False positives in the agent-attributed sample: **pending manual review** (see `logs/spot_check.md`; fill in `___ of 20`).\n")
open(os.path.join(ROOT, "summary.md"), "w", encoding="utf-8").write("\n".join(L))
print("summary written")
