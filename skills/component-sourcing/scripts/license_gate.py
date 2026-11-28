#!/usr/bin/env python3
"""Gate 1 of the component-sourcing skill, as a command.

For each npm package it reads the license of the published package (the text
that binds you) and the license GitHub detects on the repository, follows a
moved repository, and gives one verdict:

  ALLOW   the package license is on the allowed list and nothing contradicts it
  BLOCK   the package license is not on the allowed list
  REVIEW  the two sources disagree, or one of them could not be read

Examples:
  license_gate.py sonner cmdk date-fns
  license_gate.py @wordpress/components jszip@3.10.1
  license_gate.py --package-json package.json
  license_gate.py --package-json package.json --dev --json

Exit code 0 when every package is ALLOW, 1 when not. Python 3.8+, no
dependencies. Set GITHUB_TOKEN to raise the GitHub limit of 60 requests an hour.

It checks the packages you name, not what they depend on. With --package-json
it checks the latest published version of each direct dependency.
"""
import argparse, json, os, re, sys, urllib.error, urllib.parse, urllib.request

# The rule of the skill: MIT, Apache-2.0, BSD and ISC only. Change it here.
ALLOWED = {"MIT", "Apache-2.0", "ISC", "BSD-2-Clause", "BSD-3-Clause"}
UNDETECTED = {None, "", "NONE", "NOASSERTION"}
UA = {"User-Agent": "license-gate", "Accept": "application/json"}


def get_json(url, headers=None):
    """Return (data, final_url). Raises urllib.error.URLError."""
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.load(resp), resp.geturl()


def declared(meta):
    """The license an npm version declares, as one string. '' when it has none."""
    lic = meta.get("license")
    if isinstance(lic, dict):                      # old form: {"type": "MIT"}
        lic = lic.get("type")
    if not lic and isinstance(meta.get("licenses"), list):   # older form
        kinds = [x.get("type") if isinstance(x, dict) else x for x in meta["licenses"]]
        lic = " OR ".join(k for k in kinds if k)
        lic = f"({lic})" if " OR " in lic else lic
    return str(lic or "").strip()


def allowed_expr(expr):
    """True, False, or None when `expr` is not an SPDX expression we can read.

    'A OR B' passes when one side is allowed: you may pick that side.
    'A AND B' passes only when both sides are allowed.
    """
    tokens = re.findall(r"\(|\)|[A-Za-z0-9.+-]+", expr)
    if not tokens or "".join(tokens) != re.sub(r"\s+", "", expr):
        return None
    pos = 0

    def atom():
        nonlocal pos
        if pos >= len(tokens):
            raise ValueError
        tok = tokens[pos]
        pos += 1
        if tok == "(":
            val = either()
            if pos >= len(tokens) or tokens[pos] != ")":
                raise ValueError
            pos += 1
            return val
        if tok in (")", "AND", "OR", "WITH"):
            raise ValueError
        if pos < len(tokens) and tokens[pos] == "WITH":   # license + exception
            pos += 2
            return False
        return tok in ALLOWED

    def both():
        nonlocal pos
        val = atom()
        while pos < len(tokens) and tokens[pos] == "AND":
            pos += 1
            val = atom() and val
        return val

    def either():
        nonlocal pos
        val = both()
        while pos < len(tokens) and tokens[pos] == "OR":
            pos += 1
            val = both() or val
        return val

    try:
        val = either()
    except ValueError:
        return None
    if pos != len(tokens):
        return None
    # One word that is not a known shape of SPDX id ("Commercial") is not an expression.
    if len(tokens) == 1 and not re.search(r"\d|^(MIT|ISC|Unlicense|Zlib|WTFPL)$", tokens[0]):
        return None
    return val


def github_slug(repo):
    """'owner/name' from the npm repository field, or None when it is not GitHub."""
    url = repo.get("url") if isinstance(repo, dict) else repo
    if not url:
        return None
    url = str(url).strip()
    m = re.match(r"^(?:github:)?([\w.-]+)/([\w.-]+)$", url)          # shorthand
    if not m:
        m = re.search(r"github\.com[/:]([\w.-]+)/([\w.-]+?)(?:\.git)?(?:[/#?].*)?$", url)
    return f"{m.group(1)}/{m.group(2)}" if m else None


def check(spec, token=None):
    name, _, version = spec.rpartition("@") if "@" in spec[1:] else (spec, "", "")
    row = {"package": name, "version": version or "latest", "npm_license": None,
           "repo": None, "repo_license": None, "verdict": "REVIEW", "notes": []}
    try:
        meta, _ = get_json("https://registry.npmjs.org/%s/%s"
                           % (urllib.parse.quote(name, safe="@"), row["version"]))
    except urllib.error.HTTPError as exc:
        row["notes"].append("not on npm" if exc.code == 404 else f"npm answered {exc.code}")
        return row
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        row["notes"].append(f"npm could not be read: {exc}")
        return row
    row["version"] = meta.get("version", row["version"])
    row["npm_license"] = declared(meta)

    ok = allowed_expr(row["npm_license"]) if row["npm_license"] else None
    if ok is False:
        row["verdict"] = "BLOCK"
        row["notes"].append("not on the allowed list")
        return row                       # the repository cannot make this better
    if ok is None:
        row["notes"].append("no license declared" if not row["npm_license"]
                            else "not a standard license name. Read the license text")
        return row

    if re.search(r"\bOR\b", row["npm_license"]):
        picks = [t for t in re.findall(r"[A-Za-z0-9.+-]+", row["npm_license"]) if t in ALLOWED]
        row["notes"].append(f"a choice of licenses. Use it under {picks[0]}")

    slug = github_slug(meta.get("repository"))
    if not slug:
        row["notes"].append("no GitHub repository to compare with. Read the license at the source")
        return row
    row["repo"] = slug
    try:
        gh, _ = get_json(f"https://api.github.com/repos/{slug}",
                         {"Authorization": f"Bearer {token}"} if token else None)
    except urllib.error.HTTPError as exc:
        limited = exc.code in (403, 429) and exc.headers.get("x-ratelimit-remaining") == "0"
        row["notes"].append("repository not checked: GitHub rate limit. Set GITHUB_TOKEN" if limited
                            else "repository not found. It can be private or deleted" if exc.code == 404
                            else f"repository not checked: GitHub answered {exc.code}")
        return row
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        row["notes"].append(f"repository not checked: {exc}")
        return row

    if gh["full_name"].lower() != slug.lower():
        row["notes"].append(f"repository moved from {slug}")
        row["repo"] = gh["full_name"]
    if gh.get("archived"):
        row["notes"].append("repository is archived")
    row["repo_license"] = (gh.get("license") or {}).get("spdx_id") or "NONE"

    if row["repo_license"] in UNDETECTED:
        row["verdict"] = "ALLOW"
        row["notes"].append("GitHub detects no license on the repository. The package license applies")
    elif row["repo_license"] in ALLOWED:
        row["verdict"] = "ALLOW"
    else:
        row["notes"].append(f"the package says {row['npm_license']}, the repository says "
                            f"{row['repo_license']}. Read the license text")
    return row


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("packages", nargs="*", help="npm package names, with an optional @version")
    p.add_argument("--package-json", help="check the dependencies of this file")
    p.add_argument("--dev", action="store_true", help="with --package-json: devDependencies too")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()

    specs = list(a.packages)
    if a.package_json:
        try:
            with open(a.package_json, encoding="utf-8") as fh:
                pkg = json.load(fh)
            if not isinstance(pkg, dict):
                raise ValueError("not a JSON object")
        except (OSError, ValueError) as exc:
            print(f"{a.package_json}: cannot read: {exc}", file=sys.stderr)
            return 2
        for key in ["dependencies"] + (["devDependencies"] if a.dev else []):
            specs += sorted(pkg.get(key) or {})
    specs = list(dict.fromkeys(specs))
    if not specs:
        p.error("give package names or --package-json")

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    rows = [check(s, token) for s in specs]
    bad = [r for r in rows if r["verdict"] != "ALLOW"]
    if a.json:
        json.dump({"allowed": sorted(ALLOWED), "ok": not bad, "packages": rows},
                  sys.stdout, indent=1, ensure_ascii=False)
        print()
    else:
        print("| verdict | package | version | npm license | repository | repo license | notes |")
        print("|---|---|---|---|---|---|---|")
        for r in rows:
            print(f"| {r['verdict']} | {r['package']} | {r['version']} | {r['npm_license'] or '-'} | "
                  f"{r['repo'] or '-'} | {r['repo_license'] or '-'} | {'; '.join(r['notes'])} |")
        print(f"\n{len(rows) - len(bad)} of {len(rows)} allowed." +
              (" Not allowed: " + ", ".join(r["package"] for r in bad) if bad else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
