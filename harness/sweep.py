"""Runs many generated cases through both sides, in parallel, and collects every difference."""
import os, pickle
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

from . import generate, legacy, modern
from .compare import compare
from .jobs import JOBS

BATCH = 500
# The COBOL side mostly waits for file operations, so more workers than cores pays off.
WORKERS = min(28, 2 * (os.cpu_count() or 4))
# The original's results for the first batches are kept: the planted mistakes are run on them.
KEPT = legacy.ROOT / "build" / "sweep"
KEPT_BATCHES = 10


def run_batch(program, seed, number, size, source=str(modern.SOURCE)):
    clock, cases = generate.batch(program, seed, number, size)
    job = JOBS[program]
    old, new = legacy.run(job, cases, clock), modern.run(job, cases, clock, source)
    if number < KEPT_BATCHES:
        KEPT.mkdir(parents=True, exist_ok=True)
        (KEPT / f"{program}-{number}.pickle").write_bytes(pickle.dumps((clock, cases, old)))
    found, codes, allowed = [], {}, Counter()
    for index, (a, b) in enumerate(zip(old, new)):
        codes[a.return_code] = codes.get(a.return_code, 0) + 1
        diff, used_allowed = compare(program, a, b)
        allowed.update(used_allowed)
        if diff:
            found.append({"program": program, "batch": number, "case": index, "differences": diff})
    return {"program": program, "cases": len(cases), "codes": codes, "found": found,
            "allowed": allowed}


def sweep(programs, seed, cases_each, progress=None):
    totals = {p: {"cases": 0, "codes": {}, "found": [], "allowed": Counter()} for p in programs}
    sizes = [min(BATCH, cases_each - at) for at in range(0, cases_each, BATCH)]
    with ProcessPoolExecutor(WORKERS) as pool:
        jobs = [pool.submit(run_batch, p, seed, n, size) for n, size in enumerate(sizes) for p in programs]
        for done, future in enumerate(jobs, 1):
            result = future.result()
            total = totals[result["program"]]
            total["cases"] += result["cases"]
            total["found"] += result["found"]
            total["allowed"] += result["allowed"]
            for code, count in result["codes"].items():
                total["codes"][code] = total["codes"].get(code, 0) + count
            if progress:
                progress(done, len(jobs))
    return totals


def kept(program):
    """(clock, cases, the original's results) for each batch that was kept."""
    return [pickle.loads((KEPT / f"{program}-{n}.pickle").read_bytes()) for n in range(KEPT_BATCHES)
            if (KEPT / f"{program}-{n}.pickle").exists()]
