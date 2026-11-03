p = "paper/main.tex"
s = open(p, encoding="utf-8").read()
R = [
 (r"At in-principle acceptance we freeze and deposit, with a time stamp, in the preprint required by the track: the frame queries and creation-year slices, the codebook and prompts (as hashes), the pinned model identifier, the gold-standard sampling seeds, the exclusion and observability rules, and the analysis scripts (as a git tag). Any later change counts as a deviation and is documented as such.",
  r"At in-principle acceptance we freeze and deposit, with a time stamp, in the preprint required by the track: frame queries and slices, codebook and prompts (as hashes), the pinned model identifier, sampling seeds, exclusion and observability rules, and the analysis scripts (as a git tag). Any later change is a documented deviation."),
 (r"Neither was written for agent-era work, so we use SWEBOK areas only as a scoping aid.",
  r"We use SWEBOK areas only as a scoping aid."),
 (r"Surveys capture what instructors report; repositories capture what students were asked to do and how it was graded, with a version history. The price is a narrower view: only public material is seen, and mining GitHub carries known perils, such as the fact that most projects are personal and inactive~\cite{kalliamvakou2014perils}. We accept this trade because it makes change over time testable and the evidence checkable by others.",
  r"Surveys capture what instructors report; repositories capture what students were asked to do and how it was graded, with a version history. The price is a narrower view: only public material is seen, and mining GitHub has known perils, such as most projects being personal and inactive~\cite{kalliamvakou2014perils}. We accept it because change over time becomes testable and checkable by others."),
 (r"Independent variables are the grouping factors of each test. Dependent variables are the per-course quantities the tests compare. Confounds are controlled by stratified reporting, clustered resampling, and adjusted sensitivity models.",
  r"Independent variables are the grouping factors, dependent variables the per-course quantities compared. Confounds are controlled by stratified reporting, clustered resampling, and adjusted sensitivity models."),
 (r" Stage follows the declared level (course code or study year) and title: introductory programming courses form the control stratum; SE introduction, testing, design, and modeling are Intermediate; project, capstone, graduate, and AI-assisted SE courses are Advanced.",
  r" Stage follows declared level and title: introductory programming is the control stratum; SE introduction, testing, design, and modeling are Intermediate; project, capstone, graduate, and AI-assisted SE are Advanced."),
 (r"Selection is by random draw within strata, never by convenience. We report a flow of counts from frame to analyzed courses for every hypothesis, so that readers see how many courses each exclusion removes.",
  r"Selection is by random draw within strata, never by convenience, and we report a flow of counts from frame to analyzed courses for every hypothesis."),
 (r"Unlike the AIDev case, no ready-made dataset of such repositories exists, so the sampling frame is itself a pre-specified procedure.",
  r"No ready-made dataset of such repositories exists, so the sampling frame is itself a pre-specified procedure."),
 (r"Because an LLM is a measurement instrument and not a result, its choice is pre-registered and its validity is checked by the gates below. ",
  r"The LLM is a measurement instrument: its choice is pre-registered and its validity is checked by the gates below. "),
]
for a_, b_ in R:
    if a_ not in s:
        print("MISSING:", a_[:60])
        continue
    s = s.replace(a_, b_, 1)
open(p, "w", encoding="utf-8").write(s)
print("done")
