"""Check 4: the thirty-night chained run ends with identical files."""
import pickle

from harness import nights

from . import ROOT, Outcome, save

KEPT = ROOT / "build" / "nights.pickle"
NEEDED = 30


def run():
    chain = nights.thirty_nights()
    shipped = [(nights.FIRST_DAY, nights.shipped_inputs())]
    old = {"nights": nights.run_legacy(chain), "shipped": nights.run_legacy(shipped)}
    new = {"nights": nights.run_modern(chain), "shipped": nights.run_modern(shipped)}
    KEPT.write_bytes(pickle.dumps(old))
    found, allowed = nights.compare_nights(old["nights"], new["nights"])
    shipped_found, _ = nights.compare_nights(old["shipped"], new["shipped"])
    posted = sum(len(files["posted"]) // 350 for _, _, files in old["nights"])
    rejected = sum(len(files["rejects"]) // 430 for _, _, files in old["nights"])
    last = old["nights"][-1][2]
    save("4-nights", {"nights": len(chain), "first": str(chain[0][0]), "last": str(chain[-1][0]),
                      "program_runs": len(chain) * len(nights.USES), "posted": posted, "rejected": rejected,
                      "differences": found[:10], "difference_count": len(found),
                      "needed_allowed_difference": {f"{p} {name}": n for (p, name), n in sorted(allowed.items())},
                      "final_files_compared": sorted(last), "differences_on_shipped_data": len(shipped_found)})
    return Outcome(len(chain) >= NEEDED and not found and not shipped_found,
                   f"{len(found)} differences in {len(chain)} nights ({chain[0][0]} to {chain[-1][0]}), "
                   f"{posted:,} transactions posted, {rejected:,} rejected")
