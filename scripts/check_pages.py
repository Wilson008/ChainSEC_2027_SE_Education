"""Compile paper/main.tex with tectonic using a Times-metric font (TeX Gyre Termes, close to the
`times` package on Overleaf) and report where the body ends. Usage: python -I check_pages.py <tectonic.exe>
Body must end on page 6 (references may use page 7)."""
import os, re, shutil, subprocess, sys

tec = sys.argv[1]
here = os.path.dirname(os.path.abspath(__file__))
paper = os.path.join(here, "..", "paper")
tmp = os.path.join(paper, "_t")
os.makedirs(tmp, exist_ok=True)
for f in ("main.tex", "refs.bib", "pilot_numbers.tex", "IEEEtran.cls", "IEEEtran.bst"):
    shutil.copy(os.path.join(paper, f), tmp)
s = open(os.path.join(tmp, "main.tex"), encoding="utf-8").read()
s = s.replace(r"\usepackage{cite}",
              r"\usepackage{fontspec}\setmainfont{texgyretermes-regular.otf}[BoldFont=texgyretermes-bold.otf,"
              r"ItalicFont=texgyretermes-italic.otf,BoldItalicFont=texgyretermes-bolditalic.otf]" "\n"
              r"\usepackage{cite}", 1)
probe = (r"\par\makeatletter\typeout{ENDBODY page \thepage\space\if@firstcolumn COL1\else COL2\fi"
         r" used=\the\pagetotal of \the\textheight}\makeatother" "\n" r"\bibliographystyle{IEEEtran}")
s = s.replace(r"\bibliographystyle{IEEEtran}", probe, 1)
open(os.path.join(tmp, "main.tex"), "w", encoding="utf-8").write(s)
r = subprocess.run([tec, "-X", "compile", "main.tex", "--print"], cwd=tmp, capture_output=True, text=True,
                   encoding="utf-8", errors="replace")
out = r.stdout + r.stderr
for line in out.splitlines():
    if line.startswith("error") or "ENDBODY" in line or "Undefined" in line or "undefined citation" in line.lower():
        print(line[:200])
m = re.search(r"ENDBODY page (\d+)\s*(COL\d) used=([\d.]+)pt\s*of ([\d.]+)pt", out)
if m:
    page, col, used, th = int(m[1]), m[2], float(m[3]), float(m[4])
    left = (th - used) + (th if col == "COL1" else 0) + th * (2 * (6 - page))
    print(f"body ends page {page} {col} at {used / th:.0%}; free columns until end of page 6: {left / th:.2f}")
pdf = os.path.join(tmp, "main.pdf")
t = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True).stdout.decode("utf-8", "replace")
print("total pages incl. references:", len([p for p in t.split("\f") if p.strip()]))
