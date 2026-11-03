p = "paper/main.tex"
s = open(p, encoding="utf-8").read()
R = [
 (r"Third, path-based artifact proxies fire often (assignment-like paths in \pilotMacro{nAssign} repositories) but say little without course identity. We therefore sliced the frame by creation year, put university organizations and course-code patterns first, and made manual identity verification part of the gate below.",
  r"Third, path-based proxies fire often (assignment-like paths in \pilotMacro{nAssign} repositories) but say little without course identity. We therefore slice the frame by creation year, put university organizations and course-code patterns first, and verify identity manually."),
 (r"Not-applicable as non-adoption; unknown excluded vs.\ worst-case; alternative grouping of D5 and D7; mixed-effects models with university random intercepts and the confounders of Table~\ref{tab:vars}; only the manually verified subset; Legacy and New always reported separately and never pooled.",
  r"Not-applicable as non-adoption; unknown excluded vs.\ worst-case; D5 and D7 grouped differently; mixed-effects models with university random intercepts and the confounders of Table~\ref{tab:vars}; only the manually verified subset. Legacy and New are never pooled."),
 (r"In the introductory-programming control stratum, agent orchestration (D5) is not Practiced or Assessed in more than 5\% of offerings; otherwise we suspect over-labeling.",
  r"Agent orchestration (D5) is Practiced or Assessed in at most 5\% of introductory-programming offerings; more suggests over-labeling."),
 (r"Before any hypothesis is tested, each of the following must pass; none depends on the direction of a result. If a gate fails, the dependent hypotheses are reported as \emph{not testable}, and the failure and our response are documented as a deviation.",
  r"Before any hypothesis is tested, each of the following must pass; none depends on the direction of a result. If a gate fails, the dependent hypotheses are reported as \emph{not testable} and the failure is documented as a deviation."),
 (r"We therefore require 75 usable courses for H1--H2 (Legacy, with comparable pre-2023 and 2025--26 offerings). H3 uses all Intermediate and Advanced courses; H4 needs no power analysis because the sample is in the thousands of repositories.",
  r"We therefore require 75 usable Legacy courses for H1--H2. H3 uses all eligible Intermediate and Advanced courses; H4 needs no power analysis because the sample is in the thousands."),
 (r"Because course materials belong to instructors or schools, we do not redistribute them. We release metadata, repository links, commit hashes, labels, codebook, prompts, and scripts so that others can rebuild the dataset.",
  r"Course materials belong to instructors or schools and are not redistributed; we release metadata, repository links, commit hashes, labels, codebook, prompts, and scripts so that others can rebuild the dataset."),
 (r"Both authors annotate independently and adjudicate disagreements. We report Cohen's",
  r"Both authors annotate independently and adjudicate. We report Cohen's"),
 (r"A further internal threat is contamination: the LLM may have seen public course repositories in training; the gold standard and the synthetic items of PC2, written by us, are the check, since they are new text.",
  r"The LLM may also have seen public course repositories in training; the gold standard and the new text of PC2 are the check."),
]
for a_, b_ in R:
    if a_ not in s:
        print("MISSING:", a_[:60])
        continue
    s = s.replace(a_, b_, 1)
open(p, "w", encoding="utf-8").write(s)
print("done")
