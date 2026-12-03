"""Step 4: registry checks (PyPI, npm) with caching and a global rate limit of <= 5 requests/s."""
import csv, json, os, re, threading, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from collections import Counter
from common import *

CACHE = os.path.join(DATA, "registry_cache")
UA = "course-repo-pilot/1.0 (academic pilot; low-rate, cached)"
_lock, _last = threading.Lock(), [0.0]


def limiter():
    with _lock:
        wait = 0.21 - (time.time() - _last[0])
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()


def fetch(url):
    for attempt in range(5):
        limiter()
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return 404, None
            if e.code == 429 or e.code >= 500:
                time.sleep(5 * (attempt + 1)); continue
            log_error(f"registry {url[:60]} HTTP {e.code}")
            return e.code, None
        except Exception:
            time.sleep(3 * (attempt + 1))
    log_error(f"registry {url[:60]} failed after retries")
    return None, None


def safe(name):
    return re.sub(r"[^A-Za-z0-9._-]", "_", name)


def check(key):
    eco, name = key
    path = os.path.join(CACHE, f"{eco}__{safe(name)}.json")
    if os.path.exists(path):
        return key, json.load(open(path, encoding="utf-8"))
    out = {"exists": "error"}
    if eco == "pypi":
        st, d = fetch(f"https://pypi.org/pypi/{urllib.parse.quote(name)}/json")
        if st == 404:
            out = {"exists": False, "history": "unknown_history"}
        elif d:
            times = [f["upload_time_iso_8601"] for fl in d.get("releases", {}).values() for f in fl if f.get("upload_time_iso_8601")]
            out = {"exists": True, "first_release": min(times) if times else None, "latest": d["info"].get("version")}
    else:
        st, d = fetch("https://registry.npmjs.org/" + urllib.parse.quote(name, safe="@").replace("/", "%2F"))
        if st == 404:
            out = {"exists": False, "history": "unknown_history"}
        elif d:
            tm = d.get("time", {}) or {}
            vers = {}
            for v, info in (d.get("versions") or {}).items():
                sc = (info or {}).get("scripts") or {}
                vers[v] = [tm.get(v), int(any(k in sc for k in ("preinstall", "install", "postinstall")) or bool((info or {}).get("hasInstallScript")))]
            unpub = "unpublished" in tm
            out = {"exists": not unpub, "history": "unpublished" if unpub else None, "first_release": tm.get("created"),
                   "latest": (d.get("dist-tags") or {}).get("latest"), "versions": vers}
    if out["exists"] != "error":
        json.dump(out, open(path, "w", encoding="utf-8"))
    return key, out


def lev(a, b, mx=2):
    if abs(len(a) - len(b)) > mx:
        return mx + 1
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        if min(cur) > mx:
            return mx + 1
        prev = cur
    return prev[-1]


def parse_ts(s):
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(timezone.utc).replace(tzinfo=None) if s.endswith("Z") or "+" in s[10:] else datetime.fromisoformat(s)
    except Exception:
        return None


def main():
    rows = list(csv.DictReader(open(os.path.join(DATA, "dep_additions.csv"), encoding="utf-8")))
    keys = sorted({(r["ecosystem"], r["package_name"]) for r in rows if r["ecosystem"] in ("pypi", "npm") and r["pin_class"] != "non_registry"})
    print("unique packages to check", len(keys), flush=True)
    reg = {}
    with ThreadPoolExecutor(3) as ex:
        for i, (k, v) in enumerate(ex.map(check, keys), 1):
            reg[k] = v
            if i % 200 == 0:
                print(i, "checked", flush=True)
    existing = Counter(k[1] for k, v in reg.items() if v.get("exists") is True)
    out = []
    for r in rows:
        key = (r["ecosystem"], r["package_name"])
        v = reg.get(key)
        e = dict(r, exists_now="", age_at_addition_days="", young_at_addition="", not_yet_published_at_addition="", npm_install_script="", history="", lookalike_hint="")
        if v is None:
            e["exists_now"] = "not_checked"
        else:
            e["exists_now"] = {True: "true", False: "false"}.get(v["exists"], "error")
            e["history"] = v.get("history") or ""
            fr, cd = parse_ts(v.get("first_release")), parse_ts(r["commit_date"])
            if fr and cd:
                age = (cd - fr).days
                e["age_at_addition_days"] = age
                e["young_at_addition"] = int(age < 90)
                e["not_yet_published_at_addition"] = int(age < 0)
            if key[0] == "npm" and v.get("versions"):
                spec = r["version_spec"].strip()
                ver = spec if spec in v["versions"] else (v.get("latest") if v.get("latest") in v["versions"] else None)
                if ver:
                    e["npm_install_script"] = v["versions"][ver][1]
            if v["exists"] is False and v.get("history") != "unpublished":
                best = min(((lev(r["package_name"], n), -c, n) for n, c in existing.items() if n != r["package_name"]), default=None)
                if best and best[0] <= 2:
                    e["lookalike_hint"] = best[2]
        out.append(e)
    with open(os.path.join(DATA, "dep_additions_enriched.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(out[0].keys())); w.writeheader(); w.writerows(out)
    print("enriched rows", len(out), "non-existent unique", sum(1 for v in reg.values() if v.get("exists") is False), flush=True)


if __name__ == "__main__":
    main()
