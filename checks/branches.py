"""Check 2: generated inputs reach at least 90% of the branches, or each unreached one is listed.
Also runs the suite through the new programs, so no reached branch behaves differently."""
from harness import coverage, modern, suite
from harness.compare import compare
from harness.jobs import JOBS
from harness.legacy import run as run_legacy
from harness.unreached import NEVER_REACHED

from . import ROOT, Outcome, save

KEPT = ROOT / "build" / "suite.pickle"
NEEDED = 0.90


def measure(program, cases, covered, tried):
    branches = coverage.branches(program)
    missed = [branches[key] for key in sorted(set(branches) - covered)]
    old = run_legacy(JOBS[program], cases, suite.CLOCK, "probed")
    new = modern.run(JOBS[program], cases, suite.CLOCK)
    unreached = [{"program": name, "line": b.line, "paragraph": b.paragraph, "decision": b.decision[:80],
                  "outcome": b.outcome, "reason": NEVER_REACHED.get((name, b.line, b.outcome), "")}
                 for name, b in missed]
    return {"branches": len(branches), "reached": len(branches) - len(missed), "unreached": unreached,
            "cases_tried": tried, "cases_in_suite": len(cases), "with_file_error": sum(bool(c.fault) for c in cases),
            "different_from_original": sum(bool(compare(program, a, b)[0]) for a, b in zip(old, new))}, old


def run():
    import pickle
    built = suite.build_all()
    data, kept = {}, {}
    for program, (cases, covered, tried) in built.items():
        data[program], old = measure(program, cases, covered, tried)
        kept[program] = (cases, old)
    KEPT.write_bytes(pickle.dumps(kept))
    branches, reached = (sum(d[k] for d in data.values()) for k in ("branches", "reached"))
    lowest = min(d["reached"] / d["branches"] for d in data.values())
    unexplained = sum(not u["reason"] for d in data.values() for u in d["unreached"])
    different = sum(d["different_from_original"] for d in data.values())
    save("2-branches", {"programs": data, "branches": branches, "reached": reached,
                        "percent": round(100 * reached / branches, 1), "lowest_percent": round(100 * lowest, 1),
                        "unreached_without_reason": unexplained, "different_from_original": different,
                        "suite_cases": sum(d["cases_in_suite"] for d in data.values())})
    return Outcome(lowest >= NEEDED and unexplained == 0 and different == 0,
                   f"{reached} of {branches} branches ({100 * reached / branches:.1f}%), lowest program "
                   f"{100 * lowest:.1f}%; {branches - reached} unreached, {unexplained} without a reason; "
                   f"{different} suite cases differ")
