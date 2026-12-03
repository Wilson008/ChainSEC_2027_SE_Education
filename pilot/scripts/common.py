"""Shared helpers for the ChainSEC pilot. Public repositories only; never executes repository code."""
import json, os, re, shutil, time, urllib.parse, urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PROJECT = os.path.abspath(os.path.join(ROOT, ".."))
DATA = os.path.join(ROOT, "data")
PRIVATE = os.path.join(ROOT, "private")
LOGS = os.path.join(ROOT, "logs")
CLONES = os.path.join(ROOT, "_clones")
TOKEN = open(os.path.expanduser("~/.gh_token_msr"), encoding="utf-8").read().strip()


def log_error(msg):
    msg = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "<email>", str(msg))
    with open(os.path.join(LOGS, "errors.log"), "a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg[:400].replace("\n", " ") + "\n")


def gh(path, params=None, raw=False, accept="application/vnd.github+json"):
    """GitHub REST call with retry/backoff on 403/429/5xx. Returns None for 404/409/451."""
    url = "https://api.github.com" + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    for attempt in range(5):
        req = urllib.request.Request(url, headers={"Authorization": "Bearer " + TOKEN, "Accept": accept,
                                                   "X-GitHub-Api-Version": "2022-11-28"})
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                body = r.read()
                return (r.headers, body) if raw else json.loads(body)
        except urllib.error.HTTPError as e:
            if e.code in (404, 409, 451):
                return (None, None) if raw else None
            if e.code in (403, 429) or e.code >= 500:
                time.sleep(15 * (attempt + 1)); continue
            log_error(f"gh {path} HTTP {e.code}")
            return (None, None) if raw else None
        except Exception as e:
            time.sleep(3 * (attempt + 1))
    log_error(f"gh {path} failed after retries")
    return (None, None) if raw else None


def free_gb():
    return shutil.disk_usage(os.path.splitext(ROOT)[0][:3])[2] / 1e9


MANIFEST_RE = re.compile(r"(^|/)(requirements[^/]*\.txt|pyproject\.toml|Pipfile|package\.json)$")
BAD_DIR_RE = re.compile(r"(^|/)(node_modules|site-packages|venv|\.venv|vendor|dist|build|\.git)(/|$)")


def is_manifest(path):
    return bool(MANIFEST_RE.search(path)) and not BAD_DIR_RE.search(path)
