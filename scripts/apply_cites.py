import re
p = "paper/main.tex"
s = open(p, encoding="utf-8").read()
R = [
 (r"Rationale: early institutional reactions were policies and integrity measures~\cite{ali2025policies,ganguly2026policies}.",
  r"Rationale: most syllabi restrict generative AI within integrity policies~\cite{ali2025policies}, and the assessment changes educators report are mostly in-person, oral, or paper-based formats~\cite{acm2026genai}."),
 (r"Rationale: assessment is the slowest artifact to change.",
  r"Rationale: many instructors keep traditional programming assignments unchanged~\cite{acm2026genai}."),
 (r"Rationale: courses adopt what is easiest to hand over to a tool first.",
  r"Rationale: instructors name reviewing AI-generated code and debugging as skills that gain importance~\cite{acm2026genai}, but a stated priority need not appear in what students practice and are graded on."),
 (r"Rationale: H3 only shows a \emph{gap} if practice demands oversight.",
  r"Rationale: H3 only shows a \emph{gap} if practice demands oversight, and human review decides the fate of agent work~\cite{siddiq2026security,li2025rise}."),
 (r"the rest are student coursework, applications, or link lists.",
  r"the rest are student coursework, applications, or link lists, in line with the known finding that many GitHub projects are personal and inactive~\cite{kalliamvakou2014perils}."),
 (r"H1--H3 use one-sided Wilcoxon signed-rank tests on per-course paired quantities",
  r"H1--H3 use one-sided Wilcoxon signed-rank tests~\cite{wilcoxon1945} on per-course paired quantities"),
 (r"We report the Hodges--Lehmann estimate with a 95\% bootstrap interval that resamples universities, not files.",
  r"We report the Hodges--Lehmann estimate~\cite{hodges1963} with a 95\% bootstrap interval that resamples universities, not files~\cite{field2007bootstrap}."),
 (r"The four tests form one family with Holm correction at a family-wise $\alpha=0.05$.",
  r"The four tests form one family with Holm correction~\cite{holm1979} at a family-wise $\alpha=0.05$."),
 (r"zero differences are handled by the Pratt method,",
  r"zero differences are handled by the Pratt method~\cite{pratt1959},"),
 (r"are corrected for prevalence estimates with the stratified confusion matrices of the gold standard;",
  r"are corrected for prevalence estimates with the stratified confusion matrices of the gold standard, in the manner of Rogan and Gladen~\cite{rogan1978};"),
 (r"We report Cohen's $\kappa$ and,",
  r"We report Cohen's $\kappa$~\cite{cohen1960} and,"),
 (r"A second model re-labels the gold standard and a 10\% sample, and its agreement with the first is reported;",
  r"A second model re-labels the gold standard and a 10\% sample, and its agreement with the first is reported, since model--model agreement predicts when an LLM can stand in for humans~\cite{ahmed2025llm};"),
 (r"by a discrete-time (semester) event-history model with interval, right, and left censoring,",
  r"by a discrete-time (semester) event-history model~\cite{singer1993time} with interval, right, and left censoring,"),
 (r"with mixed-effects models, where country is a control",
  r"with mixed-effects models~\cite{bates2015lme4}, where country is a control"),
]
for a, b in R:
    if a not in s:
        print("MISSING:", a[:70]); continue
    s = s.replace(a, b, 1)
open(p, "w", encoding="utf-8").write(s)
