"""Runs the new TypeScript programs on cases, in the same shape as harness/legacy.py."""
import os, pathlib, re, subprocess, sys, tempfile

from . import legacy

SOURCE = legacy.ROOT / "modern" / "src"
WORKER = legacy.ROOT / "harness" / "modern_worker.ts"


def timestamp(clock):
    """The clock text given to GnuCOBOL, as the timestamp the old programs write."""
    y, mo, d, h, mi, s, hundredths = re.fullmatch(
        r"(\d+)/(\d+)/(\d+) (\d+):(\d+):(\d+)\.(\d\d)\d{7}", clock).groups()
    return f"{y}-{mo}-{d}-{h}.{mi}.{s}.{hundredths}0000"


def run(job, cases, clock, source=SOURCE):
    with tempfile.TemporaryDirectory(prefix="proofport-", ignore_cleanup_errors=True) as scratch:
        spec, cases_path, results = (pathlib.Path(scratch, n) for n in ("spec", "cases", "results"))
        spec.write_text(legacy._spec(job, probed=False))
        cases_path.write_bytes(legacy._pack(job, cases))
        done = subprocess.run(["node", str(WORKER), str(source), str(spec), str(cases_path),
                               str(results), timestamp(clock)], capture_output=True, text=True)
        if done.returncode:
            raise RuntimeError(done.stderr)
        return legacy._unpack(job, results.read_bytes())
