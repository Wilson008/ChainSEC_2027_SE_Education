# Pilot summary: dependencies in public GitHub repositories matching course keywords

> **Concentration warning.** 224 agent-attributed additions (initial manifests excluded) come from only 7 repositories, and a single repository contributes 210 of 224 (94%). The agent-attributed rows are therefore driven by one repository; a table without it is given in section 3.

All agent numbers are **lower bounds** (under-detection of agent use). The population is called *public GitHub repositories matching course keywords*, not student projects. Descriptive only, no significance tests.

## 1. Dataset

Selection funnel (each step counts repositories):

| Step | Repositories |
|---|---|
| Candidates from the two pilot frames (union, unique) | 8062 |
| With a course keyword, not archived | 1913 |
| Pushed since 2025-01-01 | 1047 |
| After removing forks, archived, private or unavailable | 1043 |
| With a Python or npm manifest | 437 |
| and at least 10 commits | 375 |
| and size at most 300 MB (pre-screen result) | 343 |
| Labeled (single rater: the model; reasons in `data/labels.csv`) | 343: course_material 209, notes_or_tutorial 22, other 43, student_project 47, unclear 22 |
| student_project + unclear, drawn for analysis (all 69; fewer than the cap of 300) | 69 |
| Cloned and analyzed | 69 (failed: 0) |

Analyzed repositories with at least one dependency addition by ecosystem: maven 10, npm 49, pypi 31. Commit dates range from 2019-04-01 to 2026-11-20. Median commits per repository: 73; median authors: 2.

## 2. Agent traces

* Repositories with any agent signal: 27 of 69 (39%).
* With an agent config file at any point in history: 18 of 69 (26%).
* With at least one commit matched by Co-authored-by trailer: 15 of 69 (22%).
* With at least one commit matched by agent account as author or committer: 6 of 69 (9%) (n<10).
* With at least one commit matched by message marker: 12 of 69 (17%).
* Agent-attributed commits: 1548 of 9983 (16%) of all commits (lower bound).
* Config file types (repositories): agents_md 14, claude_md 8, gemini_md 3, copilot_instr 2, cursorrules 2, cursor_rules_dir 1.
* Agent-attributed commits by commit year: 2023: 0/77, 2024: 0/582, 2025: 0/1917, 2026: 1548/6695.
* Course and year columns were not available in the input list, so no breakdown by course is given.

## 3. Dependency additions (initial manifests excluded)

Additions per 100 commits uses all commits of that category as the denominator. n<10 cells are flagged.

### All analyzed repositories

| Category | Commits (all) | Manifest-touching commits | Additions | Additions per 100 commits | exact | range | unpinned | non_registry | lockfile present | non-existent (of checked) | of those fixed later | young at addition (<90 d) | npm with install script | removed before HEAD | median days to removal |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| agent | 1548 | 51 | 224 | 14.5 | 215 of 224 (96%) | 9 of 224 (4%) | 0 of 224 (0%) | 0 of 224 (0%) | 10 of 224 (4%) | 0 of 224 (0%) | 0 of 0 (n/a) | 0 of 224 (0%) | 1 of 13 (8%) | 1 of 224 (0%) | 0 |
| not_attributed | 8420 | 564 | 790 | 9.4 | 58 of 790 (7%) | 707 of 790 (89%) | 24 of 790 (3%) | 1 of 790 (0%) | 560 of 790 (71%) | 2 of 737 (0%) | 0 of 2 (0%) (n<10) | 2 of 733 (0%) | 3 of 613 (0%) | 124 of 790 (16%) | 0.0 |
| dependency_bot | 15 | 5 | 0 | 0.0 | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | n/a |

### student_project only

| Category | Commits (all) | Manifest-touching commits | Additions | Additions per 100 commits | exact | range | unpinned | non_registry | lockfile present | non-existent (of checked) | of those fixed later | young at addition (<90 d) | npm with install script | removed before HEAD | median days to removal |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| agent | 1331 | 32 | 213 | 16.0 | 208 of 213 (98%) | 5 of 213 (2%) | 0 of 213 (0%) | 0 of 213 (0%) | 3 of 213 (1%) | 0 of 213 (0%) | 0 of 0 (n/a) | 0 of 213 (0%) | 1 of 3 (33%) (n<10) | 0 of 213 (0%) | n/a |
| not_attributed | 6397 | 378 | 472 | 7.4 | 46 of 472 (10%) | 401 of 472 (85%) | 24 of 472 (5%) | 1 of 472 (0%) | 281 of 472 (60%) | 2 of 425 (0%) | 0 of 2 (0%) (n<10) | 0 of 421 (0%) | 1 of 329 (0%) | 113 of 472 (24%) | 0 |
| dependency_bot | 11 | 3 | 0 | 0.0 | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | n/a |

### unclear only

| Category | Commits (all) | Manifest-touching commits | Additions | Additions per 100 commits | exact | range | unpinned | non_registry | lockfile present | non-existent (of checked) | of those fixed later | young at addition (<90 d) | npm with install script | removed before HEAD | median days to removal |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| agent | 217 | 19 | 11 | 5.1 | 7 of 11 (64%) | 4 of 11 (36%) | 0 of 11 (0%) | 0 of 11 (0%) | 7 of 11 (64%) | 0 of 11 (0%) | 0 of 0 (n/a) | 0 of 11 (0%) | 0 of 10 (0%) | 1 of 11 (9%) | 0 |
| not_attributed | 2023 | 186 | 318 | 15.7 | 12 of 318 (4%) | 306 of 318 (96%) | 0 of 318 (0%) | 0 of 318 (0%) | 279 of 318 (88%) | 0 of 312 (0%) | 0 of 0 (n/a) | 2 of 312 (1%) | 2 of 284 (1%) | 11 of 318 (3%) | 1 |
| dependency_bot | 4 | 2 | 0 | 0.0 | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | n/a |

### All analyzed repositories except the single repository that contributes most agent-attributed additions (robustness view)

| Category | Commits (all) | Manifest-touching commits | Additions | Additions per 100 commits | exact | range | unpinned | non_registry | lockfile present | non-existent (of checked) | of those fixed later | young at addition (<90 d) | npm with install script | removed before HEAD | median days to removal |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| agent | 1477 | 36 | 14 | 0.9 | 7 of 14 (50%) | 7 of 14 (50%) | 0 of 14 (0%) | 0 of 14 (0%) | 10 of 14 (71%) | 0 of 14 (0%) | 0 of 0 (n/a) | 0 of 14 (0%) | 1 of 13 (8%) | 1 of 14 (7%) | 0 |
| not_attributed | 8185 | 518 | 758 | 9.3 | 57 of 758 (8%) | 676 of 758 (89%) | 24 of 758 (3%) | 1 of 758 (0%) | 551 of 758 (73%) | 2 of 705 (0%) | 0 of 2 (0%) (n<10) | 2 of 701 (0%) | 3 of 611 (0%) | 116 of 758 (15%) | 0.0 |
| dependency_bot | 15 | 5 | 0 | 0.0 | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | 0 of 0 (n/a) | n/a |

Concentration, agent: 224 additions come from 7 repositories; the largest repository contributes 210 of 224 (94%) and the three largest 219 of 224 (98%). Read the rates above with this in mind.

Concentration, not_attributed: 790 additions come from 41 repositories; the largest repository contributes 98 of 790 (12%) and the three largest 241 of 790 (31%). Read the rates above with this in mind.

Initial-manifest additions (reported separately, template effects): 2771; agent-attributed 126, dependency_bot 0.

## 4. Repositories with an agent config file: before vs. after the file first appeared

* before config: 547 commits, 37 additions (6.8 per 100 commits); exact 2, range 32, unpinned 3, non_registry 0; lockfile present 18 of 37 (49%).
* after config: 2980 commits, 603 additions (20.2 per 100 commits); exact 250, range 353, unpinned 0, non_registry 0; lockfile present 318 of 603 (53%).

## 5. Anonymized illustrative cases

1. A runtime pypi dependency with pin class exact was added by an agent-attributed commit while no lockfile was present next to the manifest (removed before HEAD: no).
2. An npm package whose resolved version declares an install script was added by an agent-attributed commit (pin class range, dependency type dev, lockfile present: yes).
3. An agent-attributed npm addition (pin class exact) was removed again 0 day(s) later, an example of trial and error in the manifest.
4. For comparison, a pypi package that does not exist in the registry today was added in a commit without agent attribution (pin class range; removed later: no).

## 6. Threats and caveats

* Under-detection: only explicit traces (config files, trailers, bot accounts, markers) are matched; agent use without traces is invisible, and all agent numbers are lower bounds.
* Template and boilerplate effects: starter templates and course scaffolds inflate initial manifests (reported separately). Course-mandated libraries may drive additions.
* A non-existent package is not necessarily hallucinated: typos, private or local packages, workspace names, and later removals are all possible. `fixed_later` is a rough indicator only.
* Registry state is observed today, not at commit time; package age at addition uses first-release dates.
* Labels (student_project, unclear) come from a single rater reading a README head and description, and are not validated. The population is repositories matching course keywords and may include instructor templates and individual learners.
* Sample size: the student_project and unclear groups are small; cells with n<10 are flagged.
* Requirements files that rename or move between files in one commit can be double-counted; renames are treated as delete plus add.
* Case 4 and the comparison tables are descriptive; no significance tests were run.

## 7. Spot-check result

False positives in the agent-attributed sample: **0 of 20** (full messages and trailers read; 2 of the 20 are merge commits whose message carries a genuine Claude trailer, see `logs/spot_check.md`). The sample is not random across repositories and covers only 6 repositories, so it says nothing about false negatives (the non-attributed sample was not reviewed).
