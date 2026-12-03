"""Smoke test of s3_analyze.analyze() on one well-known public repository (not part of the sample)."""
import sys, time
import s3_analyze as S

repo = sys.argv[1] if len(sys.argv) > 1 else "pallets/click"
t = time.time()
res = S.analyze("T0001", repo)
print("seconds", round(time.time() - t, 1))
if not res:
    print("FAILED"); sys.exit(1)
print(res["repo"])
print("additions", len(res["rows"]), "manifest commits", len(res["mrows"]), "commits", len(res["light"]))
for r in res["rows"][:6]:
    print({k: r[k] for k in ("commit_date", "ecosystem", "package_name", "dep_type", "version_spec", "pin_class", "lockfile_present_after_commit", "is_initial_manifest", "removed_before_head", "days_until_removed")})
print("agent spot:", [s[2] for s in res["spot"] if s[4]][:5])
