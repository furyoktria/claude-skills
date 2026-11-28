#!/usr/bin/env python3
"""End-to-end check of skills/component-sourcing/scripts/license_gate.py.

Runs the command the way an agent does, on a package.json like a real SaaS
front end, against the live npm registry and the live GitHub API. Each license
the command reports is compared with a separate direct request to npm.
Writes tests/e2e-report.md and tests/e2e-report.json.

Usage: python3 tests/e2e.py        (about 12 GitHub API requests, no token needed)
"""
import json, os, subprocess, sys, tempfile, time, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = [sys.executable, os.path.join(HERE, "..", "skills", "component-sourcing", "scripts", "license_gate.py")]
results, failures = [], []


def check(name, ok, detail=""):
    results.append({"check": name, "ok": bool(ok), "detail": str(detail)})
    if not ok:
        failures.append(name)
    print(("PASS " if ok else "FAIL ") + name + (f" - {detail}" if detail else ""), flush=True)


def curl_json(url):
    out = subprocess.run(["curl", "-sSL", "--max-time", "20", url], capture_output=True, text=True).stdout
    return json.loads(out or "{}")


def npm_license(name):
    return curl_json("https://registry.npmjs.org/%s/latest" % urllib.parse.quote(name, safe="@")).get("license")


work = tempfile.mkdtemp(prefix="license-gate-e2e-")
pkg = os.path.join(work, "package.json")
json.dump({
    "name": "booking-admin",
    "dependencies": {
        "sonner": "^2.0.0",                  # plain MIT, both sources agree
        "cmdk": "^1.0.0",                    # the repository moved to another owner
        "date-fns": "^4.0.0",                # GitHub detects no license, npm says MIT
        "jszip": "^3.10.0",                  # a choice: MIT or GPL
        "@tanstack/react-table": "^8.0.0",   # scoped name, monorepo
        "@wordpress/components": "^30.0.0",  # GPL
        "@grafana/ui": "^12.0.0",            # Apache package in an AGPL repository
        "ag-grid-enterprise": "^34.0.0",     # commercial, not an SPDX name
    },
    "devDependencies": {
        "@img/sharp-libvips-darwin-arm64": "^1.0.0",   # LGPL, only with --dev
    },
}, open(pkg, "w"), indent=1)

r = subprocess.run(GATE + ["--package-json", pkg, "--json"], capture_output=True, text=True)
check("a project with blocked packages: exit code 1", r.returncode == 1, r.stderr.strip()[:200])
out = json.loads(r.stdout)
rows = {p["package"]: p for p in out["packages"]}
check("checks the 8 dependencies, and not the devDependency", len(rows) == 8 and
      "@img/sharp-libvips-darwin-arm64" not in rows, sorted(rows))
check("the result says it is not ok", out["ok"] is False)

for name in rows:
    direct = npm_license(name)
    check(f"{name}: reported license equals a direct npm request", rows[name]["npm_license"] == direct,
          f"{rows[name]['npm_license']} / {direct}")

want = {"sonner": "ALLOW", "cmdk": "ALLOW", "date-fns": "ALLOW", "jszip": "ALLOW",
        "@tanstack/react-table": "ALLOW", "@wordpress/components": "BLOCK",
        "@grafana/ui": "REVIEW", "ag-grid-enterprise": "REVIEW"}
for name, verdict in want.items():
    check(f"{name}: {verdict}", rows[name]["verdict"] == verdict,
          f"{rows[name]['verdict']}; {'; '.join(rows[name]['notes'])}")

moved = curl_json("https://api.github.com/repos/pacocoursey/cmdk").get("full_name", "")
check("cmdk: the new repository name equals what GitHub answers for the old one",
      moved and rows["cmdk"]["repo"] == moved and
      any("moved from pacocoursey/cmdk" in n for n in rows["cmdk"]["notes"]), f"{rows['cmdk']['repo']} / {moved}")
check("date-fns: says GitHub detects no license", rows["date-fns"]["repo_license"] in ("NONE", "NOASSERTION")
      and rows["date-fns"]["notes"], rows["date-fns"]["repo_license"])
check("jszip: says which side of the choice to use", any("Use it under MIT" in n for n in rows["jszip"]["notes"]),
      rows["jszip"]["notes"])
check("@grafana/ui: names both licenses", any("Apache-2.0" in n and "AGPL-3.0" in n for n in rows["@grafana/ui"]["notes"]),
      rows["@grafana/ui"]["notes"])
check("@wordpress/components: blocked with no repository request",
      rows["@wordpress/components"]["repo"] is None)

r = subprocess.run(GATE + ["--package-json", pkg, "--dev", "--json"], capture_output=True, text=True)
dev = {p["package"]: p for p in json.loads(r.stdout)["packages"]}
check("--dev adds the LGPL devDependency as BLOCK",
      dev.get("@img/sharp-libvips-darwin-arm64", {}).get("verdict") == "BLOCK", len(dev))

r = subprocess.run(GATE + ["sonner", "date-fns@4.1.0"], capture_output=True, text=True)
check("only allowed packages: exit code 0 and a table", r.returncode == 0 and "| ALLOW | date-fns | 4.1.0 |" in r.stdout
      and "2 of 2 allowed." in r.stdout, r.stdout.strip().splitlines()[-1])
r = subprocess.run(GATE + ["this-package-does-not-exist-9f3a1"], capture_output=True, text=True)
check("a package that is not on npm: REVIEW, exit code 1, no traceback",
      r.returncode == 1 and "not on npm" in r.stdout and "Traceback" not in r.stderr)
open(pkg, "w").write("{broken")
r = subprocess.run(GATE + ["--package-json", pkg], capture_output=True, text=True)
check("a broken package.json: exit code 2, no traceback", r.returncode == 2 and "Traceback" not in r.stderr)

stamp = time.strftime("%Y-%m-%d %H:%M:%S %Z")
verdict = "PASS" if not failures else "FAIL"
json.dump({"when": stamp, "result": verdict, "checks": results, "packages": list(rows.values())},
          open(os.path.join(HERE, "e2e-report.json"), "w"), indent=1)
with open(os.path.join(HERE, "e2e-report.md"), "w") as fh:
    fh.write(f"# E2E report\n\n- When: {stamp}\n- Result: {verdict} "
             f"({len(results) - len(failures)}/{len(results)} checks)\n- Sources: live npm registry, live GitHub API\n\n"
             "| check | result | detail |\n|---|---|---|\n")
    for c in results:
        fh.write(f"| {c['check']} | {'pass' if c['ok'] else '**FAIL**'} | {c['detail'].replace('|', '/')} |\n")
    fh.write("\n## What the command reported\n\n| verdict | package | version | npm | repository | repo license |\n|---|---|---|---|---|---|\n")
    for p in rows.values():
        fh.write(f"| {p['verdict']} | {p['package']} | {p['version']} | {p['npm_license'] or '-'} | "
                 f"{p['repo'] or '-'} | {p['repo_license'] or '-'} |\n")
print(f"\n{verdict}: {len(results) - len(failures)}/{len(results)} checks")
sys.exit(1 if failures else 0)
