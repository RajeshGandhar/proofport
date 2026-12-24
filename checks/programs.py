"""Check 1: four or more programs compile and run under the pinned GnuCOBOL."""
import json
from concurrent.futures import ThreadPoolExecutor

from harness import coverage, legacy, nights

from . import ROOT, Outcome, save

PINNED = "3.2.0"
NEEDED = 4


def run():
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(lambda build: build(), (legacy.build, coverage.build_probed)))
    version = legacy.compiler_version()
    _, results, _ = nights.run_legacy([(nights.FIRST_DAY, nights.shipped_inputs())])[0]
    codes = {program: result.return_code for program, result in results.items()}
    ran = [program for program, code in codes.items() if code in (0, 4)]
    lock = json.loads((ROOT / "toolchain.lock.json").read_text(encoding="utf8"))
    save("1-programs", {"compiler": version, "return_codes_on_shipped_data": codes, "ran": len(ran),
                        "pinned_packages": len(lock),
                        "download_megabytes": round(sum(package["bytes"] for package in lock) / 1e6)})
    return Outcome(len(ran) >= NEEDED and PINNED in version,
                   f"{len(ran)} programs compiled and ran under {version}")
