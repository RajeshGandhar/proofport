"""Check 5: thirty planted translation mistakes, at least 95% caught, and by which evidence."""
import pickle, tempfile
from concurrent.futures import ThreadPoolExecutor

from harness import mistakes, modern, nights, suite, sweep
from harness.compare import compare
from harness.jobs import JOBS

from . import Outcome, branches, save, thirty_nights

NEEDED = 0.95
RUNGS = ("shipped", "suite", "random", "nights")


def _first_difference(program, cases, clock, old, source):
    """Index of the first case that differs from the original, or None. A crash counts as case 0."""
    try:
        new = modern.run(JOBS[program], cases, clock, source)
    except RuntimeError:
        return 0
    return next((i for i, (a, b) in enumerate(zip(old, new)) if compare(program, a, b)[0]), None)


def _in_random_cases(program, source, kept):
    before = 0
    for clock, cases, old in kept[program]:
        at = _first_difference(program, cases, clock, old, source)
        if at is not None:
            return before + at + 1
        before += len(cases)
    return None


def _in_nights(source, inputs, old):
    try:
        found, _ = nights.compare_nights(old, nights.run_modern(inputs, source))
    except RuntimeError:
        return True
    return bool(found)


def judge(number, folder, kept, suite_results, old_nights):
    source, programs = mistakes.plant(number, folder)
    random_cases = [n for n in (_in_random_cases(p, source, kept) for p in programs) if n]
    return {"number": number + 1, "mistake": mistakes.MISTAKES[number][0], "file": mistakes.MISTAKES[number][1],
            "shipped": _in_nights(source, [(nights.FIRST_DAY, nights.shipped_inputs())], old_nights["shipped"]),
            "suite": any(_first_difference(p, suite_results[p][0], suite.CLOCK, suite_results[p][1], source) is not None
                         for p in programs),
            "random": bool(random_cases), "random_cases_needed": min(random_cases, default=None),
            "nights": _in_nights(source, nights.thirty_nights(), old_nights["nights"])}


def run():
    kept = {program: sweep.kept(program) for program in JOBS}
    suite_results = pickle.loads(branches.KEPT.read_bytes())
    old_nights = pickle.loads(thirty_nights.KEPT.read_bytes())
    with tempfile.TemporaryDirectory(prefix="proofport-", ignore_cleanup_errors=True) as folder, \
            ThreadPoolExecutor(8) as pool:
        judged = list(pool.map(lambda n: judge(n, folder, kept, suite_results, old_nights),
                               range(len(mistakes.MISTAKES))))
    caught = [m for m in judged if any(m[rung] for rung in RUNGS)]
    save("5-mistakes", {"mistakes": judged, "planted": len(judged), "caught": len(caught),
                        "caught_by": {rung: sum(m[rung] for m in judged) for rung in RUNGS},
                        "missed": [m["mistake"] for m in judged if m not in caught],
                        "random_cases_per_program": sum(len(cases) for _, cases, _ in kept["CBTRN02C"])})
    by = ", ".join(f"{rung} {sum(m[rung] for m in judged)}" for rung in RUNGS)
    return Outcome(len(judged) >= 30 and len(caught) >= NEEDED * len(judged),
                   f"{len(caught)} of {len(judged)} caught ({100 * len(caught) / len(judged):.1f}%); by evidence: {by}")
