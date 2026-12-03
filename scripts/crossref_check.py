"""Look up each reference of the ChainSEC manuscript in Crossref by title and print the bibliographic record."""
import json, urllib.parse, urllib.request

QUERIES = {
    "[1] Ohm": "Backstabber's Knife Collection: A Review of Open Source Software Supply Chain Attacks",
    "[2] Ladisa": "SoK: Taxonomy of Attacks on Open-Source Software Supply Chains",
    "[3] Zimmermann": "Small World with High Risks: A Study of Security Threats in the npm Ecosystem",
    "[4] Duan": "Towards Measuring Supply Chain Attacks on Package Managers for Interpreted Languages",
    "[5] Williams": "Research Directions in Software Supply Chain Security",
    "[6] Spracklen": "We Have a Package for You! A Comprehensive Analysis of Package Hallucinations by Code Generating LLMs",
    "[8] Prather": "The Robots are Here: Navigating the Generative AI Revolution in Computing Education",
}
for k, q in QUERIES.items():
    url = "https://api.crossref.org/works?rows=3&select=title,author,issued,page,volume,issue,container-title,DOI,type&query.bibliographic=" + urllib.parse.quote(q)
    try:
        d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "ref-check/1.0 (mailto:none)"}), timeout=40))
    except Exception as e:
        print(k, "ERROR", e); continue
    print("=====", k)
    for it in d["message"]["items"][:2]:
        au = "; ".join(f"{a.get('given', '')} {a.get('family', '')}".strip() for a in it.get("author", []))
        print(" -", (it.get("title") or ["?"])[0][:100], "|", it.get("container-title", ["-"])[0][:70], "| vol", it.get("volume"), "no", it.get("issue"), "pp", it.get("page"),
              "|", (it.get("issued", {}).get("date-parts") or [[None]])[0][0], "|", it.get("DOI"))
        print("   authors:", au[:300])
