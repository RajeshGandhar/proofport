"""Turns fixed-format COBOL lines into tokens that remember where they came from."""
import re
from dataclasses import dataclass

TOKEN = re.compile(r"""
    (?P<literal>'(?:[^']|'')*' | "(?:[^"]|"")*")
  | (?P<period>\.(?=\s|$))
  | (?P<punct>[(),:=<>*/]|>=|<=)
  | (?P<word>[^\s'"(),:=<>*/]+?(?=\.(?:\s|$)|[\s'"(),:=<>*/]|$))
""", re.X)
PICTURE = re.compile(r"\S+?(?=\.?(?:\s|$))")


@dataclass(frozen=True)
class Token:
    kind: str       # word, literal, period or punct
    text: str
    line: int       # 0-based line in the file it was read from
    column: int     # 0-based

    @property
    def upper(self):
        return self.text.upper()


def is_comment(line):
    return len(line) > 6 and line[6] in "*/"


def _scan(line_number, area, start):
    """Tokens of one line. `area` is the line cut at column 72."""
    at, after_picture = start, False
    while at < len(area):
        if area[at].isspace():
            at += 1
            continue
        match = (PICTURE if after_picture else TOKEN).match(area, at)
        if match is None:       # a literal that continues on the next line
            yield Token("open", area[at:], line_number, at)
            return
        if after_picture and match.group().upper() != "IS":
            yield Token("word", match.group(), line_number, at)
            after_picture = False
        elif not after_picture:
            token = Token(match.lastgroup, match.group(), line_number, at)
            after_picture = token.upper in ("PIC", "PICTURE")
            if token.text != ",":
                yield token
        at = match.end()


def tokenize(text):
    tokens = []
    for number, raw in enumerate(text.split("\n")):
        line = raw.expandtabs(1)
        if len(line) < 7 or is_comment(line):
            continue
        area = line[:72].ljust(72) if tokens and tokens[-1].kind == "open" or line[6] == "-" else line[:72]
        start = 7
        if line[6] == "-" and tokens and tokens[-1].kind == "open":
            head = tokens.pop()
            quote = head.text[0]
            begin = area.index(quote, 7) + 1
            end = area.find(quote, begin)
            tokens.append(Token("literal", head.text.ljust(72 - head.column) + area[begin:end + 1],
                                head.line, head.column))
            start = end + 1
        tokens.extend(_scan(number, area, start))
    return tokens


def expand_copies(tokens, load):
    """Replace COPY statements with the tokens of the copybook. `load(name)` returns its text."""
    out, i = [], 0
    while i < len(tokens):
        if tokens[i].upper == "COPY":
            out.extend(tokenize(load(tokens[i + 1].text)))
            i += 3
        else:
            out.append(tokens[i])
            i += 1
    return out
