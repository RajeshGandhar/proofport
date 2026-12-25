"""Writes everything that repeats a measured number: EVIDENCE.md, the chart, the measured
parts of README.md, and docs/programs/. Reads results/*.json only."""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from checks import load                                                         # noqa: E402
from harness import coverage, legacy                                            # noqa: E402
from reader.__main__ import describe                                            # noqa: E402
from reader.program import read_program                                         # noqa: E402

RUNGS = [("shipped", "CardDemo's own sample data"), ("suite", "Small suite built for branch coverage"),
         ("random", "Generated cases"), ("nights", "Thirty chained nights")]
INK, MUTED, BAR, GRID, SURFACE = "#191919", "#666666", "#257de0", "#e4e4e4", "#ffffff"


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf8", newline="\n")


def chart(data):
    """Horizontal bars: planted mistakes caught by each kind of evidence on its own."""
    left, width, row, top = 268, 372, 46, 78
    scale = width / data["planted"]
    height = top + row * len(RUNGS) + 34
    text = lambda x, y, s, size=13, fill=INK, more="": f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {more}>{s}</text>'
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 {height}" font-family="system-ui, Segoe UI, sans-serif" role="img" '
           f'aria-label="Planted mistakes caught by each kind of evidence, out of {data["planted"]}">',
           f'<rect width="700" height="{height}" fill="{SURFACE}"/>',
           text(20, 30, "Which evidence notices a wrong translation?", 17, more='font-weight="600"'),
           text(20, 52, f'Planted mistakes caught by each kind of evidence on its own, out of {data["planted"]}', fill=MUTED)]
    bottom = top + row * len(RUNGS)
    for tick in range(0, data["planted"] + 1, 10):
        x = left + tick * scale
        out += [f'<line x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{bottom}" stroke="{GRID}"/>',
                text(f"{x:.1f}", bottom + 18, tick, 12, MUTED, 'text-anchor="middle"')]
    for index, (rung, label) in enumerate(RUNGS):
        y, caught = top + row * index + 12, data["caught_by"][rung]
        end = left + caught * scale
        out += [text(left - 12, y + 16, label, more='text-anchor="end"'),
                f'<path d="M{left} {y}H{end - 4:.1f}a4 4 0 0 1 4 4v14a4 4 0 0 1 -4 4H{left}z" fill="{BAR}"/>' if caught else "",
                text(f"{end + 8:.1f}", y + 16, caught, more='font-weight="600"')]
    return "\n".join(line for line in out if line) + "\n</svg>\n"


def table(head, rows):
    numeric = [all(isinstance(r[i], (int, float)) for r in rows) for i in range(len(head))]
    show = lambda v: f"{v:,}" if isinstance(v, int) and not isinstance(v, bool) else str(v)
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "|".join("--:" if n else "---" for n in numeric) + "|",
                      *("| " + " | ".join(map(show, r)) + " |" for r in rows)])


def coverage_section(data):
    rows = [(p, d["branches"], d["reached"], d["cases_tried"], d["cases_in_suite"], d["with_file_error"],
             d["different_from_original"]) for p, d in data["programs"].items()]
    missed = [(u["program"], u["line"], f"`{u['decision'][:45]}`", u["outcome"], u["reason"])
              for d in data["programs"].values() for u in d["unreached"]]
    return "\n\n".join([
        "## Branch coverage of the original COBOL",
        f"{data['reached']} of {data['branches']} branch outcomes are reached ({data['percent']}%). A branch outcome is one way "
        "out of an IF, EVALUATE, inline loop or INVALID KEY test, including the ways that have no code. CBSTM03A includes its "
        "helper CBSTM03B. The suite is the smallest set found by always taking the case that adds most new branches.",
        table(["Program", "Branches", "Reached", "Cases tried", "Kept in suite", "With an injected file error", "Different from original"], rows),
        "Every outcome that is not reached, by line in the compiled source:",
        table(["Program", "Line", "Decision", "Outcome", "Why it cannot be reached"], missed)])


def cases_section(data):
    rows = [(p, d["cases"], d["unexplained"], ", ".join(f"{c}: {n:,}" for c, n in d["return_codes"].items()),
             ", ".join(f"{k}: {n:,}" for k, n in d["needed_allowed_difference"].items()) or "none")
            for p, d in data["programs"].items()]
    return "\n\n".join([
        "## Generated cases",
        f"{data['cases']:,} cases, {data['unexplained']} unexplained differences. One case is one complete run of one program on "
        "its own small files. Return code, job log and every output file are compared byte for byte.",
        table(["Program", "Cases", "Unexplained", "Return codes seen", "Cases that needed an allowed difference"], rows),
        "`harness/generate.py` makes the cases. They include amounts at and one cent around the credit limit, amounts that "
        "overflow, every sign byte, negative zero, amounts without a sign, empty, missing and unopenable files, unknown cards, "
        "accounts, groups and types, duplicate transaction ids, month ends, 29 February and blank dates, page breaks, and names "
        "with stars, double spaces and markup."])


def nights_section(data):
    allowed = "; ".join(f"{k} on {n} nights" for k, n in data["needed_allowed_difference"].items()) or "none"
    return "\n\n".join([
        "## Thirty chained nights",
        f"{data['nights']} nights, {data['first']} to {data['last']}, {data['program_runs']} program runs on each side, starting from "
        f"CardDemo's own master files: {data['posted']:,} transactions posted and {data['rejected']:,} rejected. "
        f"{data['difference_count']} differences on any night in any file, log or return code. Allowed differences needed: {allowed}.",
        "Each side keeps its own files; the sort steps between programs are written twice, in Python for the COBOL side and in "
        "`modern/src/nightly.ts` for the new side. Interest runs every night, as the brief asks for one nightly job; CardDemo's own "
        "scheduler files run it monthly. So here the cycle totals restart each night instead of growing for a month."])


def mistakes_section(data):
    mark = lambda caught: "caught" if caught else "-"
    rows = [(m["number"], m["mistake"], *(mark(m[r]) for r, _ in RUNGS), m["random_cases_needed"] or "-") for m in data["mistakes"]]
    return "\n\n".join([
        "## Planted translation mistakes",
        f"{data['caught']} of {data['planted']} caught by at least one kind of evidence. The generated cases here are the first "
        f"{data['random_cases_per_program']:,} per program. \"First at case\" is the first generated case that showed the mistake.",
        table(["#", "Mistake", "Sample data", "Suite", "Generated", "Nights", "First at case"], rows),
        "More nights are not automatically better evidence. The defects around the last account and the last transaction stay "
        "hidden there because the last shipped account expired in 2023: nothing is posted to it in these nights, so its last "
        "amount is always zero. The one shipped day is dated 2022 and does show them."])


def trust_section(data):
    isolation = [(p, d["cases"], d["changed_when_alone"], d["changed_by_probes"]) for p, d in data["isolation"].items()]
    invalid = [(p, d["cases"], d["refused"], d["identical"], len(d["wrong"])) for p, d in data["invalid_amounts"].items()]
    ignored = [(o["program"], o["operation"], o["old_code"], o["new_code"]) for o in data["unchecked_file_errors"]]
    big = data["oversized_statements"]
    return "\n\n".join([
        "## Can the evidence itself be trusted?",
        "Cases share a process to save time, and coverage uses a build with probes. Neither may change a result:",
        table(["Program", "Cases", "Changed in a fresh process", "Changed by probes"], isolation),
        "Amounts with one or more bytes that are not digits (allowed difference D-2). A refusal counts only if the bytes it names "
        "are in the input and really are not an amount; otherwise the output must match the original:",
        table(["Program", "Cases", "Refused", "Identical, amount not used", "Handled wrongly"], invalid),
        f"Statement batches around the size of the original's table (D-1): {big['cases']} cases, {big['over_capacity']} of them too "
        f"large, {len(big['wrong'])} handled wrongly.",
        "File errors the originals never look at (D-5). The old code is what the original ends with after the error:",
        table(["Program", "Failing operation", "Old code", "New code"], ignored)])


def evidence_text(results):
    written = lambda name: (ROOT / "evidence" / name).read_text(encoding="utf8").strip()
    summary = [(c["check"], c["title"], "PASS" if c["passed"] else "FAIL", c["measured"]) for c in results["summary"]["checks"]]
    return "\n\n".join([
        "# Evidence pack", "Written by `verify.py` from `results/`; do not edit. The prose parts come from `evidence/`.",
        table(["Check", "What", "Result", "Measured"], summary), written("allowed-differences.md"),
        coverage_section(results["2-branches"]), cases_section(results["3-equivalence"]), nights_section(results["4-nights"]),
        mistakes_section(results["5-mistakes"]), trust_section(results["7-trust"]), written("found-and-fixed.md"),
        written("not-shown.md")]) + "\n"


def readme_parts(results):
    mistakes, sweep, nights, branches = (results[n] for n in ("5-mistakes", "3-equivalence", "4-nights", "2-branches"))
    planted, by = mistakes["planted"], mistakes["caught_by"]
    slowest = max(m["random_cases_needed"] or 0 for m in mistakes["mistakes"])
    return {
        "lessons": "\n".join([
            f"- **Every branch covered is not enough.** The {branches['suite_cases']} cases that reach every reachable branch still "
            f"miss {planted - by['suite']} mistakes, such as a limit that is off by one cent.",
            f"- **Generated cases were the strongest evidence:** {by['random']} of {planted}. The best hidden mistake needed "
            f"{slowest:,} cases.",
            f"- **Thirty chained nights caught only {by['nights']}**, fewer than one day of sample data ({by['shipped']}), because the "
            "accounts that would show the others had expired. But the nights found a real defect in the new code that single-program "
            "cases cannot show: a record added by one program was read in the wrong order by the next."]),
        "headline": f"**CardDemo's own sample data misses {planted - by['shipped']} of {planted} planted translation mistakes. "
                    f"This evidence pack misses {planted - mistakes['caught']}.**",
        "numbers": table(["What was checked", "Result"], [
            ("Generated cases compared byte for byte", f"{sweep['cases']:,} ({sweep['fewest_per_program']:,} per program)"),
            ("Unexplained differences", f"{sweep['unexplained']}"),
            ("Branch outcomes of the COBOL reached", f"{branches['reached']} of {branches['branches']} ({branches['percent']}%)"),
            ("Chained nights with identical files", f"{nights['nights']} of {nights['nights']}" if not nights["difference_count"]
             else f"{nights['difference_count']} differences"),
            ("Planted mistakes caught", f"{mistakes['caught']} of {planted}"),
            ("Longest function in the new code", f"{results['6-maintainability']['longest'][0]['lines']} lines")]),
        "second_machine": second_machine()}


def second_machine():
    """One paragraph from results/second-machine.json, the record of a full run on another system."""
    try:
        m = load("second-machine")
    except OSError:
        return "The full run has not been repeated on a second system."
    same = m["files_compared"] - len(m["files_different"])
    text = (f"A reviewing session repeated the full run on {m['system']} ({m['compiler']}, Python "
            f"{m['python'].rsplit('.', 1)[0]}, Node {m['node'].lstrip('v').split('.')[0]}): {same} of {m['files_compared']} "
            "files that `verify.py` writes, this page included, came out identical byte for byte to the ones from Windows.")
    if m["files_different"]:
        text += " Different: " + ", ".join(f"`{n}`" for n in m["files_different"]) + "."
    return text


def fill_readme(results):
    path = ROOT / "README.md"
    text = path.read_text(encoding="utf8")
    for name, content in readme_parts(results).items():
        text = re.sub(rf"(<!-- {name} -->\n).*?(\n<!-- end -->)", lambda m: m.group(1) + content + m.group(2), text, flags=re.S)
    write(path, text)


def write_all():
    names = ("summary", "2-branches", "3-equivalence", "4-nights", "5-mistakes", "6-maintainability", "7-trust")
    results = {name: load(name) for name in names}
    write(ROOT / "EVIDENCE.md", evidence_text(results))
    write(ROOT / "docs" / "caught.svg", chart(results["5-mistakes"]))
    fill_readme(results)
    for modules in coverage.MODULES.values():
        for source in modules:
            program = read_program(legacy.BUILD / "clean" / source)
            write(ROOT / "docs" / "programs" / f"{program.name}.md", describe(program))


if __name__ == "__main__":
    write_all()
