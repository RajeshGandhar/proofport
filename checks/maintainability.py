"""Check 6: no function over 60 lines, no global mutable state, a one-page guide."""
import json, os, shutil, subprocess

from . import ROOT, Outcome, save

MODERN = ROOT / "modern"
LONGEST_ALLOWED = 60
PAGE = 60               # lines on a printed page


def _node(*command):
    return subprocess.run(["node", *command], cwd=MODERN, capture_output=True, text=True, encoding="utf8")


def install():
    if not (MODERN / "node_modules").exists():
        npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")
        subprocess.run([npm, "ci", "--ignore-scripts", "--no-audit", "--no-fund"], cwd=MODERN, check=True,
                       capture_output=True)


def run():
    install()
    measured = json.loads(_node("maintainability.ts").stdout)
    types = _node("node_modules/typescript/bin/tsc", "--noEmit")
    tests = _node("--test", "--test-reporter=tap", *sorted(str(p.relative_to(MODERN)) for p in (MODERN / "test").glob("*.test.ts")))
    passed_tests = next((int(l.split()[2]) for l in tests.stdout.splitlines() if l.startswith("# pass ")), 0)
    guide = MODERN / "GUIDE.md"
    guide_lines = len(guide.read_text(encoding="utf8").splitlines()) if guide.exists() else 0
    longest = measured["longest"][0]
    save("6-maintainability", {**measured, "guide_lines": guide_lines, "type_errors": types.stdout.count("error TS"),
                               "unit_tests_passed": passed_tests, "unit_tests_ok": tests.returncode == 0})
    good = (longest["lines"] <= LONGEST_ALLOWED and not measured["sharedState"] and 0 < guide_lines <= PAGE
            and types.returncode == 0 and tests.returncode == 0)
    return Outcome(good, f"longest of {measured['functions']} functions is {longest['lines']} lines; "
                         f"{len(measured['sharedState'])} pieces of global mutable state; guide {guide_lines} lines; "
                         f"{passed_tests} unit tests pass")
