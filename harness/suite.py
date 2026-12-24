"""Builds the small suite: the fewest generated cases that together reach every branch
outcome of the original COBOL that generated input or an injected file error can reach."""
import copy, random
from concurrent.futures import ThreadPoolExecutor

from reader.program import read_program

from . import coverage, generate, legacy
from .jobs import JOBS

CLOCK = legacy.clock_text(2024, 2, 29, 23, 59, 58, 7)
CANDIDATES = 600
ODD = 10
CHUNK = 25
FAULTY_STATUSES = ("30", "93", "10", "23")
# The originals never look at the status after these operations, so a failure there goes
# unnoticed. The new programs stop instead (allowed difference D-5); harness/refusals.py tests that.
UNCHECKED = {
    "CBTRN02C": ("READ XREFFILE", "READ ACCTFILE", "REWRITE ACCTFILE"),
    "CBACT04C": (), "CBACT01C": (),
    "CBTRN03C": ("READ CARDXREF", "READ TRANTYPE", "READ TRANCATG"),
    "CBSTM03A": ("OPEN STMTFILE", "OPEN HTMLFILE", "WRITE STMTFILE", "WRITE HTMLFILE", "CLOSE STMTFILE",
                 "CLOSE HTMLFILE"),
}


def file_operations(program):
    """Every "VERB DD" in the original that has a file status field."""
    found = []
    for source in coverage.MODULES[program]:
        parsed = read_program(legacy.BUILD / "clean" / source)
        for _, verb, names in parsed.io_statements():
            found += [f"{verb} {parsed.files[n].dd}" for n in names if parsed.files[n].status]
    return tuple(dict.fromkeys(found))


def run_probed(program, cases, pool):
    chunks = [cases[at:at + CHUNK] for at in range(0, len(cases), CHUNK)]
    return pool.map(lambda chunk: legacy.run(JOBS[program], chunk, CLOCK, "probed"), chunks)


def faulty_versions(program, base):
    for operation in file_operations(program):
        if operation in UNCHECKED[program]:
            continue
        for occurrence in (1, 2, 3, 5):
            for status in FAULTY_STATUSES:
                case = copy.copy(base)
                case.fault = f"{operation} {occurrence} {status}"
                yield case


def build(program, pool):
    """Return (chosen cases, probe numbers they reach, how many candidates were tried)."""
    rng = random.Random(f"suite/{program}")
    ordinary = [generate.GENERATORS[program](rng, ODD) for _ in range(CANDIDATES)]
    results = [r for chunk in run_probed(program, ordinary, pool) for r in chunk]
    reached = [coverage.hits(r) for r in results]
    normal_end = [i for i, r in enumerate(results) if r.return_code in (0, 4)]
    richest = max(normal_end, key=lambda i: (len(reached[i]), -i))
    faulty = list(faulty_versions(program, ordinary[richest]))
    reached += [coverage.hits(r) for chunk in run_probed(program, faulty, pool) for r in chunk]
    chosen, covered = smallest_cover(reached)
    candidates = ordinary + faulty
    return [candidates[i] for i in chosen], covered, len(candidates)


def smallest_cover(reached):
    """Greedy: keep taking the case that adds the most new branches."""
    chosen, covered = [], set()
    while True:
        best = max(range(len(reached)), key=lambda i: (len(reached[i] - covered), -i))
        if not reached[best] - covered:
            return chosen, covered
        chosen.append(best)
        covered |= reached[best]


def build_all():
    with ThreadPoolExecutor(24) as pool, ThreadPoolExecutor(len(JOBS)) as programs:
        return dict(zip(JOBS, programs.map(lambda p: build(p, pool), JOBS)))
