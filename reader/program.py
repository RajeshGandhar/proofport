"""Puts the pieces together for one program."""
import pathlib
from dataclasses import dataclass

from .flow import Parser, edges, walk
from .layout import parse_records
from .source import expand_copies, tokenize

IO_VERBS = ("OPEN", "CLOSE", "READ", "WRITE", "REWRITE")


@dataclass
class CobolFile:
    name: str
    dd: str
    organisation: str
    access: str
    key: str
    alternate_key: str
    status: str
    record: str = ""
    record_length: int = 0
    operations: tuple = ()


@dataclass
class Program:
    name: str
    files: dict
    records: list
    parser: Parser
    tokens: list

    def edges(self):
        return edges(self.parser)

    def io_statements(self):
        """Every file statement as (statement, verb, file names)."""
        by_record = {f.record: f.name for f in self.files.values()}
        for paragraph in self.parser.paragraphs:
            for s in walk(paragraph.statements):
                if s.verb in IO_VERBS:
                    words = [t.upper for t in self.tokens[s.start + 1:s.end]]
                    names = [w for w in words if w in self.files]
                    yield s, s.verb, names or [by_record[words[0]]]


def _find(tokens, *words):
    for i in range(len(tokens)):
        if all(i + k < len(tokens) and tokens[i + k].upper == w for k, w in enumerate(words)):
            return i
    return len(tokens)


def _after(words, *names):
    """The word that follows a clause such as RECORD KEY IS."""
    for i in range(len(words) - len(names)):
        if tuple(words[i:i + len(names)]) == names:
            rest = [w for w in words[i + len(names):] if w not in ("IS", "TO", "MODE")]
            return rest[0] if rest else ""
    return ""


def _selects(tokens):
    files, current = {}, None
    for token in tokens:
        if token.upper == "SELECT":
            current = []
        elif token.kind == "period" and current:
            words, current = current, None
            alternate = _after(words, "ALTERNATE", "RECORD", "KEY")
            cut = words.index("ALTERNATE") if alternate else len(words)
            files[words[0]] = CobolFile(
                words[0], _after(words, "ASSIGN"), _after(words, "ORGANIZATION") or "SEQUENTIAL",
                _after(words, "ACCESS") or "SEQUENTIAL", _after(words[:cut], "RECORD", "KEY"),
                alternate, _after(words, "STATUS"))
        elif current is not None:
            current.append(token.upper)
    return files


def _attach_records(files, tokens):
    start = _find(tokens, "FILE", "SECTION")
    end = min(_find(tokens, "WORKING-STORAGE", "SECTION"), _find(tokens, "LINKAGE", "SECTION"))
    starts = [i for i in range(start, end) if tokens[i].upper == "FD"] + [end]
    records = []
    for a, b in zip(starts, starts[1:]):
        found = parse_records(tokens[a:b])
        files[tokens[a + 1].upper].record = found[0].name
        files[tokens[a + 1].upper].record_length = max(r.length for r in found)
        records += found
    return records


def read_program(path, copy_folder=None):
    path = pathlib.Path(path)
    folder = pathlib.Path(copy_folder or path.parent)
    by_name = {p.stem.upper(): p for p in folder.iterdir() if p.suffix.lower() == ".cpy"}
    source = tokenize(path.read_bytes().decode("latin-1").replace("\r\n", "\n"))
    division = _find(source, "PROCEDURE", "DIVISION")
    data = expand_copies(source[:division],
                         lambda n: by_name[n.upper()].read_bytes().decode("latin-1").replace("\r\n", "\n"))
    name = source[_find(source, "PROGRAM-ID") + 2].text if source[_find(source, "PROGRAM-ID") + 1].kind == "period" \
        else source[_find(source, "PROGRAM-ID") + 1].text
    files = _selects(data)
    records = _attach_records(files, data)
    records += parse_records(data[_find(data, "WORKING-STORAGE", "SECTION"):])
    first = division
    while source[first].kind != "period":
        first += 1
    program = Program(name.upper(), files, records, Parser(source, first + 1).parse(), source)
    for _, verb, names in program.io_statements():
        for n in names:
            files[n].operations = tuple(dict.fromkeys(files[n].operations + (verb,)))
    return program
