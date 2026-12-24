"""python -m reader PROGRAM.cbl [COPY_FOLDER]   print one program's files, records and control flow."""
import sys

from .flow import walk
from .program import read_program


def _type(field):
    if not field.picture:
        return "group"
    if not field.digits:
        return f"text {field.length}"
    usage = {"DISPLAY": "zoned" if field.signed else "digits"}.get(field.usage, field.usage.lower())
    return f"{usage} {field.digits - field.scale}" + (f".{field.scale}" if field.scale else "")


def _record_table(record):
    lines = [f"### {record.name} ({record.length} bytes)", "",
             "| Offset | Length | Field | Type | Notes |", "|--:|--:|---|---|---|"]
    for f in record.walk():
        if f.level == 88 or f is record:
            continue
        notes = [f"repeats {f.occurs} times"] * (f.occurs > 1) + [f"same bytes as {f.redefines}"] * bool(f.redefines)
        lines.append(f"| {f.offset} | {f.length} | {f.name} | {_type(f)} | {'; '.join(notes)} |")
    return lines


def _diagram(program):
    """Paragraphs as a Mermaid graph, without the paragraphs that only report errors."""
    skip = {t for _, _, t in program.edges() if "ABEND" in t or "DISPLAY-IO-STATUS" in t}
    ids = {}
    node = lambda name: f'p{ids.setdefault(name, len(ids))}["{name}"]'
    lines = ["```mermaid", "flowchart LR"]
    for source, kind, target in program.edges():
        if source not in skip and target not in skip:
            lines.append(f"  {node(source)} -->|{kind}| {node(target)}" if kind != "perform"
                         else f"  {node(source)} --> {node(target)}")
    return lines + ["```"]


def describe(program):
    """Markdown for one program."""
    lines = [f"# {program.name}", "", "Written by `python -m reader`; do not edit.", "", "## Files", "",
             "| DD name | Organisation | Key | Length | Operations |", "|---|---|---|--:|---|"]
    for f in program.files.values():
        key = f.key + (f", alternate {f.alternate_key}" if f.alternate_key else "")
        lines.append(f"| {f.dd} | {f.organisation.lower()} | {key} | {f.record_length} | {', '.join(f.operations).lower()} |")
    decisions = {}
    for b in program.parser.branches:
        decisions[b.paragraph] = decisions.get(b.paragraph, 0) + 1
    lines += ["", "## Paragraphs", "", "| Paragraph | Statements | Branch outcomes |", "|---|--:|--:|"]
    lines += [f"| {p.name} | {sum(1 for _ in walk(p.statements))} | {decisions.get(p.name, 0)} |"
              for p in program.parser.paragraphs if p.statements]
    lines += ["", "## Control flow", "", "Error reporting paragraphs are left out.", "", *_diagram(program), "",
              "## Records", ""]
    for record in program.records:
        if record.children:
            lines += _record_table(record) + [""]
    return "\n".join(lines).rstrip() + "\n"


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    sys.stdout.reconfigure(encoding="utf8")
    print(describe(read_program(*sys.argv[1:])), end="")
