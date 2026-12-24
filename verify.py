"""Runs every acceptance check in SPEC.md from a clean state.

    python verify.py            everything; the large sweep takes most of the time
    python verify.py --quick    about 15 minutes; a small sweep, so check 3 is marked PART

Exit code 0 only if every check passes. In a quick run check 3 counts as good if the small
sweep found no unexplained difference; that is for CI and is not acceptance.
"""
import shutil, sys, time, traceback

from checks import (ROOT, branches, equivalence, maintainability, planted_mistakes, programs,
                    results_folder, save, thirty_nights, trust)
from tools import evidence, fetch_toolchain

QUICK_CASES = 5_000


def clean():
    """Everything below is rebuilt or measured again. Downloads are kept; their hashes are pinned."""
    for folder in (ROOT / "build", results_folder()):
        shutil.rmtree(folder, ignore_errors=True)


def plan(quick):
    sweep = (lambda: equivalence.run(QUICK_CASES)) if quick else equivalence.run
    return [
        ("1", "Four or more programs compile and run under pinned GnuCOBOL", programs.run),
        ("2", "Inputs reach 90% of branches, or unreached ones are listed", branches.run),
        ("4", "The 30-day chained run ends with identical files", thirty_nights.run),
        ("6", "Small functions, no global mutable state, one-page guide", maintainability.run),
        ("+", "The evidence itself can be trusted (extra, not in SPEC.md)", trust.run),
        ("3", "No unexplained difference in 50,000 cases per program", sweep),
        ("5", "30 planted mistakes, 95% or more caught", planted_mistakes.run),
    ]


def label(row, quick):
    number, _, passed, measured = row
    if quick and number == "3" and measured.startswith("0 unexplained"):
        return "PART"
    return "PASS" if passed else "FAIL"


def attempt(check):
    try:
        outcome = check()
        return (outcome.passed, outcome.measured) if outcome else (True, "")
    except Exception as error:                      # one broken check must not hide the others
        traceback.print_exc()
        return False, f"stopped by {type(error).__name__}: {error}"


def main():
    quick = "--quick" in sys.argv[1:]
    sys.stdout.reconfigure(encoding="utf8", errors="replace")
    clean()
    fetch_toolchain.main()
    rows, began = [], time.time()
    for number, title, check in plan(quick):
        print(f"[{number}] {title} ...", flush=True)
        started = time.time()
        passed, measured = attempt(check)
        rows.append((number, title, passed, measured))
        print(f"    {label(rows[-1], quick)}  {measured}  ({time.time() - started:.0f} s)", flush=True)

    print("\nAcceptance checks" + (" (quick run: check 3 was not run in full)" if quick else ""))
    rows.sort(key=lambda row: (row[0] == "+", row[0]))
    for row in rows:
        print(f"{label(row, quick)}  {row[0]}  {row[1]}\n         {row[3]}")
    save("summary", {"quick": quick, "checks": [
        {"check": n, "title": t, "passed": p, "measured": m} for n, t, p, m in rows]})
    good = all(label(row, quick) != "FAIL" for row in rows)
    if not quick:
        written, problem = attempt(evidence.write_all)
        good = good and written
        print("\nEVIDENCE.md, README.md and docs/ updated" if written else f"\nEvidence pack not written: {problem}")
    print(f"\n{('QUICK CHECKS PASS' if quick else 'ALL CHECKS PASS') if good else 'SOME CHECKS FAIL'} after {(time.time() - began) / 60:.0f} minutes")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
