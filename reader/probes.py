"""Writes a copy of a program with a probe on every branch outcome and a fault hook
after every file statement. Nothing else about the source changes."""
from collections import defaultdict


def branch_id(base, index):
    return f"{base + index:04d}"


def _insertions(program, base):
    at_token = defaultdict(list)
    for s, verb, names in program.io_statements():
        for name in names:
            file = program.files[name]
            if file.status:
                label = f"{verb} {file.dd}"
                at_token[s.end] += [f"CALL 'PPFAULT' USING BY CONTENT '{label:<18}'",
                                    f"     BY REFERENCE {file.status}"]
    for index, b in enumerate(program.parser.branches):
        before, after = b.wrap
        lines = [before, f"CALL 'PPCOV' USING BY CONTENT '{branch_id(base, index)}'", after]
        at_token[b.probe_at] += [line for line in lines if line]
    return at_token


def add_probes(text, program, base):
    lines = text.split("\n")
    by_line = defaultdict(list)
    for index, inserted in _insertions(program, base).items():
        token = program.tokens[index]
        by_line[token.line].append((token.column, inserted))
    out = []
    for number, line in enumerate(lines):
        start = 0
        for column, inserted in sorted(by_line.get(number, []), key=lambda pair: pair[0]):
            head = line[start:column]
            if head.strip():
                out.append(" " * start + head if start else head)
            out += [" " * 11 + text for text in inserted]
            start = column
        out.append(" " * start + line[start:] if start else line)
    return "\n".join(out)
