# Citation wording check (3 Nov 2026)

How each citation was checked. **Full text** = I read the source text itself. **Abstract** = I compared against the abstract or landing page as returned by a fetch tool, which returned paraphrases and short excerpts, not verbatim abstracts; I did not read the full paper. **Metadata** = title, year, pages, DOI matched through Crossref and the URL answered with HTTP 200 or a DOI redirect.

| Key | What the paper says (claim) | Source says | Checked against |
|---|---|---|---|
| li2026aidev | 932,791 PRs, five agents, 116,211 repos | Same numbers; curated subset 33,596 PRs from 2,807 repos with >100 stars | Abstract |
| li2026aidev75m | v5, cutoff 2026-03-31, ~7.7M PRs, ~961k repos; popular subset ~25.4k repos, 542k reviews, 291k review comments; v5 fully paginates sub-resources, older versions truncated at 30 | Same (dataset card) | Dataset card |
| li2025rise | Agents often faster, PRs accepted less frequently | "although agents often outperform humans in speed, their PRs are accepted less frequently" | Abstract |
| pinna2026compare | Acceptance differs by task type | Documentation 82.1% vs new features 66.1% accepted | Abstract |
| siddiq2026security | Security-related agent PRs: lower merge rates, longer review times | Same; the authors attribute it to closer human scrutiny | Abstract |
| hassan2024se3 | Intent-first, conversation-oriented development between developers and AI teammates | Same wording | Abstract |
| huang2025control | Professional developers control agents through planning and supervision, not "vibe coding" | "Professional developers don't vibe, they control"; 13 field observations and a survey of 99 | Abstract |
| kam2025skills | Competency framework derived from developer work | Study with 21 developers; four skill domains | Abstract |
| alenezi2026native | Literature review; central challenge is judgment, verification, orchestration | Systematic review of 48 publications; same claim | Abstract |
| acm2026genai | 763 responses, ~500 beyond first question; 412 who gave a country came from 49; 69% of 512 believe software-creation skills changed; assessment changes mostly in-person/oral/paper; many keep traditional assignments; instructors name AI-code review and debugging as important | Same (sections 2.3.1, 2.3.5, 3.1, 3.2) | **Full text** |
| ali2025policies | Most syllabi prohibit or restrict GenAI, mostly within integrity policies | 98 syllabi from 54 R1 institutions; same findings | Abstract and page |
| mcdonald2024institutional | Most of 116 institutions encourage use | 116 US R1 universities; most encourage use | Abstract |
| ganguly2026policies | Institutional guidance more favorable than course-level uptake | "institutional guidance is more pro-use, at the course-level the uptake is still guarded" | Abstract |
| geng2026mapping | Codes objectives, assessments, topics, tools of 23 public syllabi, upper-division courses addressing GenAI in SE | Same | Abstract |
| bouvier2025rest | Research concentrated on introductory programming; upper-level courses (SE among them) a gap | "notable gap" in upper-level courses incl. software engineering | Abstract |
| prather2023robots | Reviewed 71 primary articles; surveyed students and instructors | Same | Search summary and Crossref |
| mahmoud2026judgment | Outcomes depend on prior knowledge, scaffolding, verification, task design, assessment | Same | Abstract |
| ahmed2025llm | LLM-human agreement comparable to human-human on some tasks; model-model agreement predicts replaceability | Same | Search summary |
| ernst2023rr | Registered reports: protocol reviewed before data collection, guard against questionable research practices | Same | Search summary and Crossref |
| kalliamvakou2014perils | Most GitHub projects are personal and inactive | Same | Search summary and Crossref |
| ralph2021standards | Empirical standards include one for repository mining | Same | Search summary |
| se2014 | Most recent dedicated undergraduate SE guideline we know of | Published 23 Feb 2015 | Metadata |
| swebok4 | Body of knowledge, 18 knowledge areas; v4.0a on 25 Sep 2025 | Same | Publisher page |
| wilcoxon1945, pratt1959, hodges1963, holm1979, cohen1960, rogan1978, field2007bootstrap, singer1993time, bates2015lme4 | Used only as method references (test, correction, estimator) | Titles, years, pages match | Metadata (Crossref); holm1979 has no DOI, JSTOR link answers 200 |

## Corrections made during the check

* The ACM report is titled "ACM Task Force on Generative AI and Programming Assessment: Final Report". The earlier draft said "763 educators from 49 countries"; the 49 countries come from the 412 who gave a country, so the text now says so.
* The 98-syllabus paper (Ali et al.) and arXiv 2402.01659 (116 institutions) are different papers; the earlier draft mixed them. Both are now cited correctly.
* The Bouvier et al. report was first attached to the wrong arXiv number (2511.15768 is a different working group); it is now cited by its ACM DOI.
* "Gu et al. (2026)" from the idea document could not be found and is not cited.
* Rationales of H2 and H3 previously made unsupported claims ("assessment is the slowest artifact", "easiest to hand over to a tool"); they now rest on the ACM report.
