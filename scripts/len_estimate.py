"""Rough length estimate of paper/main.tex: plain-text characters of prose, tables and figures."""
import re

s = open("paper/main.tex", encoding="utf-8").read()
body = s.split(r"\begin{document}")[1].split(r"\bibliographystyle")[0]


def strip(t):
    t = re.sub(r"\\(cite|ref|label)\{[^}]*\}", "", t)
    t = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?", "", t)
    t = re.sub(r"[{}$\\~]", " ", t)
    return re.sub(r"\s+", " ", t)


envs = re.compile(r"\\begin\{(table\*?|figure\*?)\}(.*?)\\end\{\1\}", re.S)
prose = strip(envs.sub("", body))
print("prose chars", len(prose), "words", len(prose.split()))
for m in envs.finditer(body):
    print(m.group(1), len(strip(m.group(2))))
