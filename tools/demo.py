"""One night on both systems, compared file by file.

    python tools/demo.py                 the original COBOL against the new programs
    python tools/demo.py --mistake 11    the same with planted mistake 11 in the new programs
"""
import argparse, pathlib, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from harness import legacy, mistakes, modern, nights                            # noqa: E402
from harness.compare import compare                                             # noqa: E402
from tools import fetch_toolchain                                               # noqa: E402


def show(old_night, new_night):
    """Print one line per program; returns how many programs differ."""
    different = 0
    for program, old in old_night[1].items():
        new = new_night[1][program]
        if program == "CBTRN02C":                    # accounts change again later in the night
            old.files["ACCTFILE"] = new.files["ACCTFILE"] = b""
        found, _ = compare(program, old, new)
        different += bool(found)
        size = sum(len(content or b"") for content in old.files.values()) + len(old.sysout)
        print(f"{program}  code {old.return_code} and {new.return_code}  {size:>9,} bytes  "
              f"{'DIFFERENT' if found else 'identical'}")
        for what, detail in found[:3]:
            print(f"    {what}: {detail}")
    return different


def main():
    options = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    options.add_argument("--mistake", type=int, choices=range(1, len(mistakes.MISTAKES) + 1), metavar="1-30")
    chosen = options.parse_args().mistake
    sys.stdout.reconfigure(encoding="utf8", errors="replace")
    if not (legacy.TOOLCHAIN / "bin").exists():
        fetch_toolchain.main()
    legacy.build()
    night = [(nights.FIRST_DAY, nights.night_inputs(0, nights.FIRST_DAY))]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        source = modern.SOURCE
        if chosen:
            print(f"Planted mistake: {mistakes.MISTAKES[chosen - 1][0]}")
            source, _ = mistakes.plant(chosen - 1, folder)
        return 1 if show(nights.run_legacy(night)[0], nights.run_modern(night, source)[0]) else 0


if __name__ == "__main__":
    sys.exit(main())
