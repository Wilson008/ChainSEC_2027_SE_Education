"""Manifest parsers. Pure text/JSON/TOML parsing: repository code is never executed."""
import json, re, tomllib


def pep503(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def pin_py(spec):
    spec = (spec or "").strip()
    if not spec:
        return "unpinned"
    if re.match(r"^={2,3}\s*[\w.+!-]+$", spec) and "*" not in spec:
        return "exact"
    return "range"


def pin_npm(spec):
    s = (spec or "").strip()
    if s in ("", "*", "latest", "x", "X", "next") or re.fullmatch(r"[xX*]([.][xX*])*", s):
        return "unpinned"
    if re.match(r"^(git\+|git:|github:|gitlab:|bitbucket:|https?:|file:|link:|workspace:|portal:|patch:)", s) or re.match(r"^[\w.-]+/[\w.-]+(#.*)?$", s) and not s.startswith("@"):
        return "non_registry"
    if re.fullmatch(r"v?\d+(\.\d+){0,2}([-+][\w.+-]+)?", s) and not re.search(r"[xX*]", s):
        return "exact"
    return "range"


REQ_RE = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)\s*(\[[^\]]*\])?\s*(.*)$")


def parse_requirements(text):
    out = []
    for raw in text.splitlines():
        line = raw.split(" #")[0].strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("-"):
            m = re.match(r"^-e\s+(git\+|http|\S+#egg=)", line)
            if m and "#egg=" in line:
                out.append((pep503(line.split("#egg=")[1].split("&")[0]), line, "runtime", "non_registry"))
            continue
        if re.match(r"^(git\+|https?://|file:|\.{0,2}/)", line):
            egg = re.search(r"#egg=([\w.-]+)", line)
            if egg:
                out.append((pep503(egg.group(1)), line, "runtime", "non_registry"))
            continue
        line = line.split(";")[0].strip()
        m = REQ_RE.match(line)
        if not m:
            continue
        name, _, rest = m.groups()
        rest = rest.strip()
        if rest.startswith("@"):
            out.append((pep503(name), rest, "runtime", "non_registry"))
        else:
            out.append((pep503(name), rest, "runtime", pin_py(rest)))
    return out


def _pep508(s, dep_type):
    s = s.split(";")[0].strip()
    m = REQ_RE.match(s)
    if not m:
        return None
    name, _, rest = m.groups()
    rest = rest.strip()
    if rest.startswith("@"):
        return (pep503(name), rest, dep_type, "non_registry")
    return (pep503(name), rest, dep_type, pin_py(rest))


def _poetry_table(tbl, dep_type):
    out = []
    for name, v in (tbl or {}).items():
        if name.lower() == "python":
            continue
        if isinstance(v, str):
            spec = v
            pin = "unpinned" if v.strip() in ("*", "") else ("exact" if re.fullmatch(r"v?\d+(\.\d+)*", v.strip()) or v.strip().startswith("==") else "range")
        elif isinstance(v, dict):
            if any(k in v for k in ("git", "path", "url")):
                spec, pin = json.dumps({k: v[k] for k in v if k in ("git", "path", "url")})[:80], "non_registry"
            else:
                spec = str(v.get("version", "*"))
                pin = "unpinned" if spec.strip() in ("*", "") else ("exact" if re.fullmatch(r"v?\d+(\.\d+)*", spec.strip()) or spec.strip().startswith("==") else "range")
        elif isinstance(v, list):
            spec, pin = "multiple", "range"
        else:
            continue
        out.append((pep503(name), spec, dep_type, pin))
    return out


def parse_pyproject(text):
    d = tomllib.loads(text)
    out = []
    proj = d.get("project", {})
    for s in proj.get("dependencies", []) or []:
        r = _pep508(s, "runtime")
        if r: out.append(r)
    for grp in (proj.get("optional-dependencies", {}) or {}).values():
        for s in grp:
            r = _pep508(s, "optional")
            if r: out.append(r)
    for grp in (d.get("dependency-groups", {}) or {}).values():
        for s in grp:
            if isinstance(s, str):
                r = _pep508(s, "dev")
                if r: out.append(r)
    tp = d.get("tool", {}).get("poetry", {})
    out += _poetry_table(tp.get("dependencies"), "runtime")
    out += _poetry_table(tp.get("dev-dependencies"), "dev")
    for g in (tp.get("group", {}) or {}).values():
        out += _poetry_table(g.get("dependencies"), "dev")
    for s in d.get("tool", {}).get("uv", {}).get("dev-dependencies", []) or []:
        r = _pep508(s, "dev")
        if r: out.append(r)
    return out


def parse_pipfile(text):
    d = tomllib.loads(text)
    return _poetry_table(d.get("packages"), "runtime") + _poetry_table(d.get("dev-packages"), "dev")


def parse_setup(text, path):
    out = []
    if path.endswith("setup.cfg"):
        m = re.search(r"install_requires\s*=\s*\n?((?:[ \t]+.+\n?)+)", text)
        items = [l.strip() for l in m.group(1).splitlines()] if m else []
    else:
        m = re.search(r"install_requires\s*=\s*\[(.*?)\]", text, re.S)
        items = re.findall(r"""['"]([^'"]+)['"]""", m.group(1)) if m else []
    for s in items:
        r = _pep508(s, "runtime")
        if r: out.append(r)
    return out


def parse_package_json(text):
    d = json.loads(text)
    out = []
    if not isinstance(d, dict):
        return out
    for key, dt in (("dependencies", "runtime"), ("devDependencies", "dev"), ("peerDependencies", "peer"), ("optionalDependencies", "optional")):
        for name, spec in (d.get(key) or {}).items():
            if isinstance(spec, str):
                out.append((name, spec, dt, pin_npm(spec)))
    return out


def parse_maven(text):
    return [(f"{g}:{a}", "", "runtime", "range") for g, a in re.findall(r"<dependency>\s*<groupId>([^<]+)</groupId>\s*<artifactId>([^<]+)</artifactId>", text, re.S)]


def parse_gradle(text):
    return [(f"{g}:{a}", v or "", "runtime", "range") for g, a, v in
            re.findall(r"""(?:implementation|api|compile|compileOnly|runtimeOnly|testImplementation|annotationProcessor)\s*\(?\s*['"]([\w.\-]+):([\w.\-]+)(?::([\w.\-+]+))?['"]""", text)]


def classify_path(path):
    base = path.rsplit("/", 1)[-1]
    if re.fullmatch(r"requirements[^/]*\.txt", base): return "pypi", "requirements"
    if base == "pyproject.toml": return "pypi", "pyproject"
    if base == "Pipfile": return "pypi", "pipfile"
    if base in ("setup.py", "setup.cfg"): return "pypi", "setup"
    if base == "package.json": return "npm", "package_json"
    if base == "pom.xml": return "maven", "maven"
    if re.fullmatch(r"build\.gradle(\.kts)?", base): return "maven", "gradle"
    return None, None


def parse_manifest(path, text):
    eco, kind = classify_path(path)
    fn = {"requirements": lambda t: parse_requirements(t), "pyproject": parse_pyproject, "pipfile": parse_pipfile,
          "setup": lambda t: parse_setup(t, path), "package_json": parse_package_json, "maven": parse_maven, "gradle": parse_gradle}[kind]
    try:
        return eco, fn(text), None
    except Exception as e:
        return eco, [], f"{type(e).__name__}"
