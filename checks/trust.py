"""Checks on the evidence itself. Not in SPEC.md, but the six checks mean little without them:
is a case in a shared process the same as a case in a fresh one, do the probes change the
programs, and do the deliberate refusals happen only for the reasons given."""
import random, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

from harness import coverage, generate, legacy, refusals
from harness.jobs import JOBS
from harness.suite import CLOCK

from . import ROOT, Outcome, save

FRESH_EACH, REFUSALS_EACH, OVERSIZED = 60, 200, 100


def _cases(program):
    rng = random.Random(f"trust/{program}")
    return [generate.GENERATORS[program](rng, 5) for _ in range(FRESH_EACH)]


def isolation(program, pool):
    """Cases whose result changes in a process of its own, or in the build with probes."""
    cases, job = _cases(program), JOBS[program]
    together = legacy.run(job, cases, CLOCK)
    alone = list(pool.map(lambda case: legacy.run(job, [case], CLOCK)[0], cases))
    probed = legacy.run(job, cases, CLOCK, "probed")
    same = lambda a, b: (a.return_code, a.sysout, a.files) == (b.return_code, b.sysout, b.files)
    return {"cases": len(cases), "changed_when_alone": sum(not same(a, b) for a, b in zip(together, alone)),
            "changed_by_probes": sum(not same(a, b) for a, b in zip(together, probed))}


def run():
    coverage.build_probed()
    with ThreadPoolExecutor(16) as pool, ThreadPoolExecutor(8) as checks:
        isolated = {p: checks.submit(isolation, p, pool) for p in JOBS}
        invalid = {p: checks.submit(refusals.invalid_amounts, p, REFUSALS_EACH) for p in JOBS}
        oversized = checks.submit(refusals.oversized_statements, OVERSIZED)
        unchecked = checks.submit(refusals.unchecked_failures)
        data = {"isolation": {p: f.result() for p, f in isolated.items()},
                "invalid_amounts": {p: f.result() for p, f in invalid.items()},
                "oversized_statements": oversized.result(), "unchecked_file_errors": unchecked.result()}
    tests = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"], cwd=ROOT,
                           capture_output=True, text=True)
    if tests.returncode:
        print(tests.stderr, flush=True)
    data["reader_tests_pass"] = tests.returncode == 0
    changed = sum(i["changed_when_alone"] + i["changed_by_probes"] for i in data["isolation"].values())
    wrong = sum(len(d["wrong"]) for d in data["invalid_amounts"].values()) + len(data["oversized_statements"]["wrong"])
    not_stopped = sum(o["new_code"] not in refusals.STOPPED for o in data["unchecked_file_errors"])
    save("7-trust", data)
    return Outcome(changed == wrong == not_stopped == 0 and data["reader_tests_pass"],
                   f"{changed} of {FRESH_EACH * len(JOBS)} cases change in a fresh process or with probes; "
                   f"{wrong} of {REFUSALS_EACH * len(JOBS) + OVERSIZED} refusal cases handled wrongly; "
                   f"{not_stopped} of {len(data['unchecked_file_errors'])} ignored file errors still ignored; "
                   f"reader tests {'pass' if data['reader_tests_pass'] else 'FAIL'}")
