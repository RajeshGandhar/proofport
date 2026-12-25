"""After a full `verify.py` on another system: is every file it wrote the same, byte for byte, as the committed one?

    python3 verify.py
    python3 tools/second_machine.py      writes results/second-machine.json

Results carry no dates or durations, so on an unchanged system nothing should move. This records whether that also
holds on a different operating system and compiler build.
"""
import json, os, pathlib, platform, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from harness import legacy                                                      # noqa: E402

WRITTEN = ["results", "docs", "EVIDENCE.md", "README.md"]
RECORD = "results/second-machine.json"


def git(*args):
    done = subprocess.run(["git", *args], cwd=ROOT, capture_output=True)
    if done.returncode:
        sys.exit(f"git {' '.join(args)} failed: {done.stderr.decode(errors='replace')}")
    return done.stdout


def main():
    names = [n for n in git("ls-files", "--", *WRITTEN).decode().splitlines() if n != RECORD]
    different = [n for n in names if (ROOT / n).read_bytes() != git("show", f"HEAD:{n}")]
    node = subprocess.run(["node", "--version"], capture_output=True, text=True).stdout.strip()
    record = {
        "system": platform.system(), "python": platform.python_version(), "node": node,
        "compiler": legacy.compiler_version(), "commit": git("rev-parse", "HEAD").decode().strip(),
        "ran_as_root": hasattr(os, "geteuid") and os.geteuid() == 0,
        "files_compared": len(names), "files_different": different}
    text = json.dumps(record, indent=2, sort_keys=True) + "\n"
    (ROOT / RECORD).write_text(text, encoding="utf8", newline="\n")
    print(f"{len(names) - len(different)} of {len(names)} written files are identical to the committed ones.")
    return 1 if different else 0


if __name__ == "__main__":
    sys.exit(main())
