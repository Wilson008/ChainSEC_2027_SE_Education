p = "paper/main.tex"
s = open(p, encoding="utf-8").read()
R = [
 (r"with the stratified confusion matrices of the gold standard; an ordinary bootstrap",
  r"with the stratified confusion matrices of the gold standard, in the manner of Rogan and Gladen~\cite{rogan1978}; an ordinary bootstrap"),
 (r"\usepackage{tikz}" "\n" r"\usetikzlibrary{positioning,arrows.meta}",
  r"\usepackage{tikz}" "\n" r"\usetikzlibrary{positioning,arrows.meta}" "\n"
  r"\usepackage[colorlinks=true,linkcolor=blue!50!black,citecolor=blue!50!black,urlcolor=blue!50!black]{hyperref}"),
]
for a, b in R:
    if a not in s:
        print("MISSING:", a[:70]); continue
    s = s.replace(a, b, 1)
open(p, "w", encoding="utf-8").write(s)
