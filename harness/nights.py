"""The thirty-night run: both systems start from the shipped CardDemo master files and each
carries its own files forward from night to night. Nothing is copied between the two."""
import datetime, json, pathlib, random, subprocess, tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from . import legacy, modern
from .compare import compare
from .generate import TYPES, reference
from .jobs import JOBS, Case, Result
from .records import pack, transaction

FIRST_DAY = datetime.date(2024, 2, 10)      # so the run crosses 29 February and a month end
WORKER = legacy.ROOT / "harness" / "modern_nights.ts"
# Program file name -> shared file name, for each program.
USES = {
    "CBTRN02C": {"DALYTRAN": "daily", "XREFFILE": "cardlinks", "ACCTFILE": "accounts",
                 "TCATBALF": "categorybalances", "TRANFILE": "posted", "DALYREJS": "rejects"},
    "CBACT04C": {"TCATBALF": "categorybalances", "XREFFILE": "cardlinks", "DISCGRP": "rates",
                 "ACCTFILE": "accounts", "TRANSACT": "interest"},
    "CBSTM03A": {"TRNXFILE": "bycard", "XREFFILE": "cardlinks", "CUSTFILE": "customers", "ACCTFILE": "accounts",
                 "STMTFILE": "statements.txt", "HTMLFILE": "statements.html"},
    "CBTRN03C": {"TRANFILE": "forreport", "CARDXREF": "cardlinks", "TRANTYPE": "types",
                 "TRANCATG": "categories", "DATEPARM": "daterange", "TRANREPT": "report.txt"},
    "CBACT01C": {"ACCTFILE": "accounts", "OUTFILE": "extract.flat", "ARRYFILE": "extract.repeating",
                 "VBRCFILE": "extract.variable"},
}


def master_files():
    """The shipped data. The account group sits where the shipped records leave it."""
    return {"accounts": pack(reference("acctdata.txt", 300), 11),
            "cardlinks": pack(reference("cardxref.txt", 50), 16),
            "customers": pack(reference("custdata.txt", 500), 9),
            "categorybalances": pack(reference("tcatbal.txt", 50), 17),
            "rates": pack(reference("discgrp.txt", 50), 16),
            "types": pack(reference("trantype.txt", 60), 2),
            "categories": pack(reference("trancatg.txt", 60), 6)}


HIGHEST_GOOD_CODE = 4


def kinds_with_a_rate():
    """Interest stops at a transaction type that has no default rate, so nights use the others."""
    rated = {r[10:16] for r in reference("discgrp.txt", 50) if r.startswith("DEFAULT")}
    return [kind for kind in TYPES if "".join(kind) in rated]


def night_inputs(number, day):
    """At most six transactions per card per night, so a statement never exceeds ten lines."""
    rated = kinds_with_a_rate()
    rng = random.Random(f"night/{number}")
    records = []
    for link in reference("cardxref.txt", 50):
        kinds = [rated[int(link[25:36]) % len(rated)], ("01", "0001"), ("02", "0001")]
        for _ in range(rng.choice([0, 1, 1, 2, 3, 6])):
            type, category = rng.choice(kinds)
            amount = rng.choice([rng.randint(1, 30_000), rng.randint(1, 30_000), rng.randint(1, 900_000), -rng.randint(1, 60_000)])
            made = day - datetime.timedelta(days=rng.choice([0, 0, 1]))
            records.append((link[:16], amount, type, category, made))
    for _ in range(3):
        records.append(("4000000000000000", 1000, "01", "0001", day))    # a card nobody has
    rng.shuffle(records)
    daily = [transaction(f"{day:%y%m%d}{n:010d}", card, amount, type, category,
                         f"{made} {rng.randrange(24):02d}:15:00.000000", description="Purchase at Corner Shop")
             for n, (card, amount, type, category, made) in enumerate(records)]
    return {"daily": pack(daily), "daterange": f"{day} {day}".ljust(80).encode()}


def shipped_inputs():
    """The one day of transactions that CardDemo ships."""
    return {"daily": pack(reference("dailytran.txt", 350)),
            "daterange": b"2024-02-10 2024-02-10".ljust(80)}


def thirty_nights(count=30):
    days = [FIRST_DAY + datetime.timedelta(days=n) for n in range(count)]
    return [(day, night_inputs(n, day)) for n, day in enumerate(days)]


def clock_for(day):
    return legacy.clock_text(day.year, day.month, day.day, 23, 30, 0, day.day)


def _records(content, length):
    return [content[at:at + length] for at in range(0, len(content), length)]


def _arrange_for_printing(files, day):
    """The SORT steps of COMBTRAN, CREASTMT and TRANREPT, from their control statements."""
    both = _records(files["posted"], 350) + _records(files["interest"], 350)
    combined = sorted(both, key=lambda r: r[:16])
    files["combined"] = b"".join(combined)
    files["bycard"] = b"".join(sorted((r[262:278] + r[:262] + r[278:328] + b" " * 22 for r in combined),
                                      key=lambda r: r[:32]))
    today = [r for r in combined if r[304:314] == str(day).encode()]
    files["forreport"] = b"".join(sorted(today, key=lambda r: r[262:278]))


def _step(program, files, day):
    """Run one original program on the shared files; returns its result."""
    job, uses = JOBS[program], USES[program]
    parm = str(day).encode() if job.takes_parm else b""
    case = Case({f.dd: files[uses[f.dd]] for f in job.files if f.direction != "out"}, parm=parm)
    return legacy.run(job, [case], clock_for(day))[0]


def run_legacy(nights):
    """Per night: ({program: Result}, shared files)."""
    files, history = master_files(), []
    with ThreadPoolExecutor(12) as pool:
        for day, inputs in nights:
            files = {**files, **inputs}
            results = {}
            for program in ("CBTRN02C", "CBACT04C"):
                results[program] = _step(program, files, day)
                files.update({USES[program][dd]: content for dd, content in results[program].files.items()})
                if results[program].return_code not in (0, HIGHEST_GOOD_CODE):
                    raise RuntimeError(f"night {day}: {program} ended with {results[program].return_code}; "
                                       "the generated input should not cause that")
            _arrange_for_printing(files, day)
            # These three only read the shared files, so the next night need not wait for them.
            printing = {p: pool.submit(_step, p, dict(files), day) for p in ("CBSTM03A", "CBTRN03C", "CBACT01C")}
            history.append((day, results, printing, dict(files)))
        return [(day, {**results, **{p: f.result() for p, f in printing.items()}}, files)
                for day, results, printing, files in history]


def run_modern(nights, source=modern.SOURCE):
    """The same shape, from the new nightly job working in its own folder."""
    with tempfile.TemporaryDirectory(prefix="proofport-", ignore_cleanup_errors=True) as scratch:
        work = pathlib.Path(scratch)
        (work / "shared").mkdir()
        for name, content in master_files().items():
            (work / "shared" / name).write_bytes(content)
        for day, inputs in nights:
            (work / "in" / str(day)).mkdir(parents=True)
            for name, content in inputs.items():
                (work / "in" / str(day) / name).write_bytes(content)
        (work / "days.json").write_text(json.dumps(
            [{"day": str(day), "timestamp": modern.timestamp(clock_for(day))} for day, _ in nights]))
        done = subprocess.run(["node", str(WORKER), str(source), str(work)], capture_output=True, text=True)
        if done.returncode:
            raise RuntimeError(done.stderr)
        return [_read_night(work / "out" / str(day), day) for day, _ in nights]


def _read_night(folder, day):
    results = {}
    for program, uses in USES.items():
        path = folder / f"{program}.log"
        if not path.exists():
            results[program] = Result(None, b"", {f.dd: None for f in JOBS[program].outputs})
            continue
        log, _, code = path.read_bytes().rpartition(b"CODE ")
        outputs = {}
        for f in JOBS[program].outputs:
            content = folder / uses[f.dd]
            outputs[f.dd] = content.read_bytes() if content.exists() else None
        results[program] = Result(int(code), log, outputs)
    shared = {p.name: p.read_bytes() for p in folder.iterdir() if p.suffix != ".log"}
    return day, results, shared


def compare_nights(old_nights, new_nights):
    """Differences per night, over logs, codes, outputs and the files passed between programs."""
    found, allowed = [], Counter()
    for (day, old, old_files), (_, new, new_files) in zip(old_nights, new_nights):
        for program in JOBS:
            # The accounts file is updated twice a night; only its final state is kept on the new side.
            if program == "CBTRN02C":
                old[program].files["ACCTFILE"] = new[program].files["ACCTFILE"] = b""
            unexplained, used = compare(program, old[program], new[program])
            allowed.update((program, name) for name in used)
            found += [(str(day), program, *d) for d in unexplained]
        for name in ("accounts", "categorybalances", "combined", "bycard", "forreport"):
            if old_files[name] != new_files.get(name):
                found.append((str(day), "shared file", name, ""))
    return found, allowed
