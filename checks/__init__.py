"""One module per acceptance check. Each has run() -> Outcome."""
import json, pathlib, sys
from dataclasses import dataclass

ROOT = pathlib.Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
QUICK_RESULTS = ROOT / "build" / "quick-results"


@dataclass
class Outcome:
    passed: bool
    measured: str


def results_folder():
    """A quick run must not overwrite the results of a full one."""
    return QUICK_RESULTS if "--quick" in sys.argv[1:] else RESULTS


def save(name, data):
    """Results carry no dates or durations, so an unchanged system gives unchanged files."""
    results_folder().mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, indent=2, sort_keys=True) + "\n"
    (results_folder() / f"{name}.json").write_text(text, encoding="utf8", newline="\n")


def load(name):
    return json.loads((RESULTS / f"{name}.json").read_text(encoding="utf8"))
