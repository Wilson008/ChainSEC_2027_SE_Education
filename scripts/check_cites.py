"""Cross-check keys cited in paper/main.tex against paper/refs.bib."""
import re

bib = open("paper/refs.bib", encoding="utf-8").read()
tex = open("paper/main.tex", encoding="utf-8").read()
b = set(re.findall(r"^@\w+\{([^,]+),", bib, re.M))
c = set()
for m in re.findall(r"\\cite\{([^}]*)\}", tex):
    c.update(x.strip() for x in m.split(","))
print("bib", len(b), "cited", len(c), "uncited", sorted(b - c), "missing", sorted(c - b))
