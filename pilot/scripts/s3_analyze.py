"""Steps 1-5 of chainsec_pilot_analysis.md for each sampled repository.
Bare blobless clone -> agent traces -> dependency additions -> survival -> delete the clone.
Repository content is only parsed as text; nothing from a clone is ever executed."""
import csv, json, os, random, re, shutil, stat, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
import yaml
from common import *
from parsers import *

CFG = yaml.safe_load(open(os.path.join(ROOT, "config", "agent_patterns.yaml"), encoding="utf-8"))
CFILES = [(c["name"], re.compile(c["regex"], re.I)) for c in CFG["repo_config_files"]]
CS = CFG["commit_signals"]
KW = re.compile(r"\b(" + "|".join(CS["coauthor_keywords"]) + r")\b", re.I)
CLAUDE_NAME = re.compile(CS["coauthor_claude_name_regex"], re.I)
CLAUDE_MAIL = re.compile(CS["coauthor_claude_email_regex"], re.I)
ACCT = [re.compile(x, re.I) for x in CS["agent_account_regexes"]]
GENERIC_KW = re.compile("|".join(CS["agent_keywords_for_generic_bot"]), re.I)
DEPBOT = re.compile("|".join(CS["dependency_bot_regexes"]), re.I)
MARK = [re.compile(x, re.I) for x in CS["message_markers"]]
TRAILER = re.compile(r"^\s*co-authored-by:\s*(.+?)\s*$", re.I | re.M)
LOCKS = {"pypi": {"poetry.lock", "Pipfile.lock", "uv.lock"}, "npm": {"package-lock.json", "yarn.lock", "pnpm-lock.yaml"}, "maven": set()}
ENV = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_ASKPASS="echo", GCM_INTERACTIVE="never")
STOP = threading.Event()


def git(d, *args, input=None, timeout=900):
    p = subprocess.run(["git", "-c", "core.quotePath=false", "-C", d, *args], input=input, capture_output=True, timeout=timeout, env=ENV)
    return p.stdout, p.returncode


def sgit(d, *args, **kw):
    out, rc = git(d, *args, **kw)
    return out.decode("utf-8", "replace"), rc


def rm_tree(path):
    def onerr(fn, p, exc):
        try:
            os.chmod(p, stat.S_IWRITE); fn(p)
        except Exception:
            pass
    for _ in range(3):
        shutil.rmtree(path, onexc=lambda fn, p, e: onerr(fn, p, e)) if os.path.exists(path) else None
        if not os.path.exists(path):
            return
        time.sleep(1)


def agent_signals(c):
    """c: dict with msg, an, ae, cn, ce. Returns (agent_types, dependency_bot)."""
    types = set()
    ident = " ".join([c["an"], c["ae"], c["cn"], c["ce"]])
    if DEPBOT.search(ident):
        return types, True
    for m in TRAILER.finditer(c["msg"]):
        t = m.group(1)
        name = t.split("<")[0].strip()
        mail = t.split("<")[1] if "<" in t else ""
        if KW.search(name) or (KW.search(mail) and "noreply.github.com" not in mail.lower().replace("copilot", "")) or CLAUDE_NAME.match(name) or CLAUDE_MAIL.search(mail):
            types.add("coauthor")
    for rx in ACCT:
        if rx.search(ident):
            if rx.pattern == r"\[bot\]" and not GENERIC_KW.search(ident):
                continue
            types.add("bot_account"); break
    for rx in MARK:
        if rx.search(c["msg"]):
            types.add("message_marker"); break
    return types, False


def parse_dt(s):
    try:
        return datetime.fromisoformat(s)
    except Exception:
        return None


def read_blobs(d, oids):
    """Batch-fetch missing blobs, then read them. Returns {oid: text or None}."""
    oids = [o for o in set(oids) if o and set(o) != {"0"}]
    res = {}
    if not oids:
        return res
    for i in range(0, len(oids), 400):
        chunk = oids[i:i + 400]
        out, rc = git(d, "-c", "fetch.negotiationAlgorithm=noop", "fetch", "origin", "--no-tags", "--no-write-fetch-head",
                      "--recurse-submodules=no", "--filter=blob:none", "--stdin", input=("\n".join(chunk) + "\n").encode(), timeout=900)
        if rc != 0:
            log_error("batch blob fetch failed; falling back to lazy fetch")
    inp = ("\n".join(oids) + "\n").encode()
    out, rc = git(d, "cat-file", "--batch", input=inp, timeout=1800)
    pos = 0
    for o in oids:
        nl = out.find(b"\n", pos)
        if nl < 0:
            break
        hdr = out[pos:nl].decode("utf-8", "replace").split()
        if len(hdr) == 3 and hdr[1] == "blob":
            size = int(hdr[2]); body = out[nl + 1:nl + 1 + size]; pos = nl + 1 + size + 1
            res[o] = body.decode("utf-8", "replace") if size <= 2_000_000 else None
        else:
            res[o] = None; pos = nl + 1
    return res


def analyze(rid, repo):
    d = os.path.join(CLONES, rid + ".git")
    rm_tree(d)
    out, rc = git(CLONES, "clone", "--bare", "--filter=blob:none", "--no-tags", "--quiet", f"https://github.com/{repo}.git", d, timeout=900)
    if rc != 0 or not os.path.isdir(d):
        log_error(f"{rid} clone failed")
        return None
    try:
        # --- commits
        raw, _ = sgit(d, "log", "--format=%x1e%H%x1f%aI%x1f%an%x1f%ae%x1f%cn%x1f%ce%x1f%B")
        commits = {}
        for rec in raw.split("\x1e"):
            if not rec.strip():
                continue
            f = rec.split("\x1f", 6)
            if len(f) < 7:
                continue
            h, ad, an, ae, cn, ce, msg = f
            commits[h.strip()] = dict(h=h.strip(), date=ad, an=an, ae=ae, cn=cn, ce=ce, msg=msg)
        branch = sgit(d, "symbolic-ref", "--short", "HEAD")[0].strip()
        # --- raw file changes (non-merge commits)
        rawlog, _ = sgit(d, "log", "--raw", "--no-abbrev", "--no-renames", "--no-merges", "--format=%x01%H")
        changes, cur = {}, None
        for line in rawlog.splitlines():
            if line.startswith("\x01"):
                cur = line[1:].strip(); changes[cur] = []
            elif line.startswith(":") and cur:
                meta, _, path = line.partition("\t")
                p = meta.split()
                changes[cur].append((p[4][0], p[2], p[3], path))
        # --- agent config files
        cfg_first = {}
        for h, chs in changes.items():
            dt = commits.get(h, {}).get("date", "")
            for st, o, n, path in chs:
                if st == "D":
                    continue
                for name, rx in CFILES:
                    if rx.search(path) and (name not in cfg_first or dt < cfg_first[name]):
                        cfg_first[name] = dt
        first_cfg = min(cfg_first.values()) if cfg_first else None
        # --- manifest-touching commits
        touch = {}
        for h, chs in changes.items():
            ms = [(st, o, n, p) for st, o, n, p in chs if classify_path(p)[0] and not BAD_DIR_RE.search(p)]
            if ms:
                touch[h] = ms
        oids = [x for ms in touch.values() for st, o, n, p in ms for x in (o, n)]
        head_tree, _ = sgit(d, "ls-tree", "-r", "HEAD")
        head_m = {}
        for line in head_tree.splitlines():
            meta, _, path = line.partition("\t")
            if classify_path(path)[0] and not BAD_DIR_RE.search(path):
                head_m[path] = meta.split()[2]
        blobs = read_blobs(d, oids + list(head_m.values()))
        lock_cache = {}

        def lock_present(h, path, eco):
            dirn = path.rsplit("/", 1)[0] + "/" if "/" in path else ""
            key = (h, dirn)
            if key not in lock_cache:
                names, _ = sgit(d, "ls-tree", "--name-only", h, dirn) if dirn else sgit(d, "ls-tree", "--name-only", h)
                lock_cache[key] = {n.rsplit("/", 1)[-1] for n in names.splitlines()}
            return bool(lock_cache[key] & LOCKS.get(eco, set()))

        # --- per-commit signals, light commit table
        sig = {}
        for h, c in commits.items():
            types, dbot = agent_signals(c)
            sig[h] = (types, dbot)
        order = sorted(commits.values(), key=lambda c: c["date"])
        authors = {c["ae"].lower() for c in commits.values()}
        light, rows, mrows, parse_errors = [], [], [], 0
        timeline = {}   # path -> list of (date, hash, names_after or None)
        for h, c in sorted(commits.items(), key=lambda kv: kv[1]["date"]):
            types, dbot = sig[h]
            cfg_at = bool(first_cfg and c["date"] >= first_cfg)
            tm = h in touch
            light.append([rid, c["date"][:10], int(bool(types)), int(dbot), int(cfg_at), int(tm)])
            if not tm:
                continue
            n_add_commit, all_initial, eco_set = 0, True, set()
            for st, o, n, path in touch[h]:
                eco, kind = classify_path(path)
                new_txt = blobs.get(n) if st != "D" else None
                old_txt = blobs.get(o) if st != "A" else None
                new_set = None
                if st != "D":
                    if new_txt is None:
                        parse_errors += 1
                    else:
                        _, new_deps, err = parse_manifest(path, new_txt)
                        parse_errors += bool(err)
                        new_set = {x[0] for x in new_deps}
                        newmap = {x[0]: x for x in new_deps}
                timeline.setdefault(path, []).append((c["date"], h, new_set))
                if st == "D" or new_set is None:
                    continue
                if st != "A":
                    all_initial = False
                old_names = set()
                if old_txt is not None:
                    _, old_deps, err = parse_manifest(path, old_txt)
                    old_names = {x[0] for x in old_deps}
                eco_set.add(eco)
                for name in sorted(new_set - old_names):
                    _, spec, dtype, pin = newmap[name]
                    lk = lock_present(h, path, eco)
                    n_add_commit += 1
                    rows.append(dict(repo_id=rid, commit_hash=h[:8], commit_date=c["date"][:10], ecosystem=eco, package_name=name,
                                     dep_type=dtype, version_spec=spec[:60], pin_class=pin, lockfile_present_after_commit=int(lk),
                                     agent_attributed=int(bool(types)), dependency_bot=int(dbot), repo_has_agent_config_at_commit=int(cfg_at),
                                     is_initial_manifest=int(st == "A"), manifest_kind=kind, _path=path, _date=c["date"]))
            mrows.append([rid, h[:8], c["date"][:10], int(bool(types)), int(dbot), int(cfg_at), int(all_initial and bool(eco_set)), n_add_commit])
        # --- survival
        head_names = {}
        for path, oid in head_m.items():
            txt = blobs.get(oid)
            if txt is None:
                continue
            eco, deps, _ = parse_manifest(path, txt)
            head_names.setdefault(eco, set()).update(x[0] for x in deps)
            head_names[path] = {x[0] for x in deps}
        for r in rows:
            tl = timeline.get(r["_path"], [])
            idx = next((i for i, t in enumerate(tl) if t[1] and t[0] == r["_date"] and t[1][:8] == r["commit_hash"]), None)
            removed_date = None
            if idx is not None:
                for t in tl[idx + 1:]:
                    if t[2] is None or r["package_name"] not in t[2]:
                        removed_date = t[0]; break
            still = r["package_name"] in head_names.get(r["_path"], set()) or (removed_date is not None and r["package_name"] in head_names.get(r["ecosystem"], set()))
            if removed_date is not None and not still:
                a, b = parse_dt(r["_date"]), parse_dt(removed_date)
                r["removed_before_head"], r["days_until_removed"] = 1, (b - a).days if a and b else ""
            else:
                r["removed_before_head"], r["days_until_removed"] = 0, ""
            r.pop("_path"); r.pop("_date")
        n_agent = sum(1 for h in commits if sig[h][0]); n_bot = sum(1 for h in commits if sig[h][1])
        ds = sorted(c["date"] for c in commits.values())
        repo_row = dict(repo_id=rid, default_branch=branch, n_commits=len(commits), first_commit=ds[0][:10] if ds else "",
                        last_commit=ds[-1][:10] if ds else "", n_authors=len(authors), has_agent_config=int(bool(cfg_first)),
                        config_types=";".join(sorted(cfg_first)), first_config_date=(first_cfg or "")[:10],
                        n_agent_commits=n_agent, n_dependency_bot_commits=n_bot,
                        n_agent_coauthor=sum(1 for h in commits if "coauthor" in sig[h][0]),
                        n_agent_account=sum(1 for h in commits if "bot_account" in sig[h][0]),
                        n_agent_marker=sum(1 for h in commits if "message_marker" in sig[h][0]),
                        n_manifest_commits=len(touch), n_additions=len(rows), ecosystems=";".join(sorted({r["ecosystem"] for r in rows})),
                        parse_errors=parse_errors)
        spot = []
        for h, c in commits.items():
            first = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "<email>", c["msg"].strip().splitlines()[0] if c["msg"].strip() else "")[:110]
            spot.append((rid, h[:8], ",".join(sorted(sig[h][0])) or ("dependency_bot" if sig[h][1] else "-"), first, bool(sig[h][0])))
        return dict(repo=repo_row, rows=rows, mrows=mrows, light=light, spot=spot)
    finally:
        rm_tree(d)


def append_csv(path, rows, header=None):
    new = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new and header:
            w.writerow(header)
        w.writerows(rows)


def main():
    ids = [r for r in csv.DictReader(open(os.path.join(PRIVATE, "sample_ids.csv"), encoding="utf-8"))]
    idmap = {r["repo_id"]: r["repo"] for r in csv.DictReader(open(os.path.join(PRIVATE, "id_map.csv"), encoding="utf-8"))}
    done = set()
    rp = os.path.join(DATA, "repos_raw.csv")
    if os.path.exists(rp):
        done = {r["repo_id"] for r in csv.DictReader(open(rp, encoding="utf-8"))}
    todo = [r["repo_id"] for r in ids if r["repo_id"] not in done]
    print("to do", len(todo), "already done", len(done), "free GB", round(free_gb(), 1), flush=True)
    lock = threading.Lock()
    counter = [0]
    spot_all = []
    t0 = time.time()

    def work(rid):
        if STOP.is_set():
            return rid, "skipped"
        try:
            return rid, analyze(rid, idmap[rid])
        except Exception as e:
            log_error(f"{rid} analyze exception {type(e).__name__}: {e}")
            return rid, None

    with ThreadPoolExecutor(5) as ex:
        futs = [ex.submit(work, rid) for rid in todo]
        for fu in as_completed(futs):
            rid, res = fu.result()
            if res == "skipped":
                continue
            with lock:
                counter[0] += 1
                if res:
                    rr = res["repo"]
                    append_csv(rp, [list(rr.values())], list(rr.keys()))
                    if res["rows"]:
                        ks = [k for k in res["rows"][0].keys()]
                        append_csv(os.path.join(DATA, "dep_additions.csv"), [[r[k] for k in ks] for r in res["rows"]], ks)
                    append_csv(os.path.join(DATA, "manifest_commits.csv"), res["mrows"],
                               ["repo_id", "commit_hash", "commit_date", "agent_attributed", "dependency_bot", "has_config_at_commit", "initial_only", "n_additions"])
                    append_csv(os.path.join(DATA, "commits_light.csv"), res["light"],
                               ["repo_id", "date", "agent_attributed", "dependency_bot", "has_config_at_commit", "touches_manifest"])
                    spot_all.extend(res["spot"])
                else:
                    append_csv(os.path.join(DATA, "repos_failed.csv"), [[rid]], ["repo_id"])
                if counter[0] % 10 == 0:
                    fg = free_gb()
                    print(f"{counter[0]}/{len(todo)} done, free {fg:.1f} GB, {time.time() - t0:.0f}s", flush=True)
                    if fg < 15:
                        STOP.set()
                        print("STOP: free disk below 15 GB", flush=True)
    # spot check sample
    random.seed(42)
    ag = [s for s in spot_all if s[4]]; non = [s for s in spot_all if not s[4]]
    sa = random.sample(ag, min(20, len(ag))); sn = random.sample(non, min(20, len(non)))
    with open(os.path.join(LOGS, "spot_check.md"), "w", encoding="utf-8") as f:
        f.write("# Spot check (manual review pending)\n\nFalse positives found in the agent-attributed sample: ___ of %d (pending)\n\n" % len(sa))
        for title, sample in (("Agent-attributed", sa), ("Not attributed", sn)):
            f.write(f"## {title} ({len(sample)} commits)\n\n| repo | commit | matched signal | first line of message (e-mails removed) |\n|---|---|---|---|\n")
            for s in sample:
                f.write(f"| {s[0]} | {s[1]} | {s[2]} | {s[3].replace('|', '/')} |\n")
            f.write("\n")
    print("finished", flush=True)


if __name__ == "__main__":
    main()
