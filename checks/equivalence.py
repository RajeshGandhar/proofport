"""Check 3: no unexplained difference over 50,000 generated cases for each program."""
import time

from harness import sweep
from harness.jobs import JOBS

from . import Outcome, save

CASES_EACH = 50_000
SEED = "acceptance"


def _progress():
    started = time.time()

    def show(done, total):
        if done % 25 == 0 or done == total:
            left = (time.time() - started) / done * (total - done) / 60
            print(f"      {done * 100 // total}% of the sweep done, about {left:.0f} min left", flush=True)
    return show


def run(cases_each=CASES_EACH, name="3-equivalence"):
    totals = sweep.sweep(list(JOBS), SEED, cases_each, _progress())
    data = {p: {"cases": t["cases"], "unexplained": len(t["found"]), "examples": t["found"][:3],
                "return_codes": {str(k): v for k, v in sorted(t["codes"].items())},
                "needed_allowed_difference": dict(sorted(t["allowed"].items()))} for p, t in totals.items()}
    fewest = min(d["cases"] for d in data.values())
    unexplained = sum(d["unexplained"] for d in data.values())
    save(name, {"programs": data, "cases": sum(d["cases"] for d in data.values()), "fewest_per_program": fewest,
                "unexplained": unexplained, "seed": SEED})
    return Outcome(fewest >= CASES_EACH and unexplained == 0,
                   f"{unexplained} unexplained differences in {fewest:,} cases for each of {len(data)} programs")
