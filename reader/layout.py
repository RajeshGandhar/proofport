"""Record layouts: offset, length, type and scale of every field."""
import re
from dataclasses import asdict, dataclass, field

BINARY = {"COMP", "BINARY", "COMP-4", "COMP-5", "COMPUTATIONAL"}
PACKED = {"COMP-3", "PACKED-DECIMAL", "COMPUTATIONAL-3"}


@dataclass
class Field:
    level: int
    name: str
    picture: str = ""
    usage: str = "DISPLAY"
    occurs: int = 1
    redefines: str = ""
    offset: int = 0
    length: int = 0             # of one occurrence
    digits: int = 0
    scale: int = 0
    signed: bool = False
    conditions: dict = field(default_factory=dict)
    children: list = field(default_factory=list)

    def walk(self):
        yield self
        for child in self.children:
            yield from child.walk()

    def as_dict(self):
        data = asdict(self)
        data["children"] = [child.as_dict() for child in self.children]
        return data


def expand_picture(picture):
    return re.sub(r"(.)\((\d+)\)", lambda m: m.group(1) * int(m.group(2)), picture.upper())


def measure(item):
    """Fill in length, digits, scale and sign from the picture and usage."""
    if item.usage == "POINTER":
        item.length = 8
        return
    shape = expand_picture(item.picture)
    if set(shape) <= set("S9V"):
        whole, _, fraction = shape.replace("S", "").partition("V")
        item.digits, item.scale = len(whole + fraction), len(fraction)
        item.signed = shape.startswith("S")
        if item.usage in PACKED:
            item.length = item.digits // 2 + 1
        elif item.usage in BINARY:
            item.length = 2 if item.digits <= 4 else 4 if item.digits <= 9 else 8
        else:
            item.length = item.digits
    else:
        item.length = len(shape.replace("V", "").replace("S", ""))


def _literal(tokens, i):
    while tokens[i].upper in ("VALUE", "VALUES", "IS", "ARE", "ALL"):
        i += 1
    return tokens[i].text


def _entry(tokens):
    level = int(tokens[0].text)
    named = len(tokens) > 1 and tokens[1].upper not in ("PIC", "PICTURE", "VALUE", "REDEFINES", "OCCURS")
    item = Field(level, tokens[1].upper if named else "FILLER")
    if level == 88:
        item.conditions["value"] = _literal(tokens, 2)
        return item
    for i in range(1, len(tokens)):
        word = tokens[i].upper
        if word in ("PIC", "PICTURE"):
            item.picture = tokens[i + 1].text if tokens[i + 1].upper != "IS" else tokens[i + 2].text
        elif word == "OCCURS":
            item.occurs = int(tokens[i + 1].text)
        elif word == "REDEFINES":
            item.redefines = tokens[i + 1].upper
        elif tokens[i].kind == "word" and (word in BINARY | PACKED or word == "POINTER"):
            item.usage = word
    return item


def _place(item, offset):
    item.offset = offset
    if not item.children:
        if item.picture or item.usage == "POINTER":
            measure(item)
        return item.length * item.occurs
    at, starts = offset, {}
    for child in item.children:
        if not child.usage or child.usage == "DISPLAY":
            child.usage = item.usage
        start = starts.get(child.redefines, at)
        starts[child.name] = start
        size = _place(child, start)
        at = max(at, start + size)
    item.length = at - offset
    return item.length * item.occurs


def parse_records(tokens):
    """All 01-level records in a run of data division tokens, in order."""
    roots, stack, current = [], [], []
    for token in tokens:
        if token.kind != "period":
            current.append(token)
            continue
        entry, current = current, []
        if not entry or not re.fullmatch(r"\d\d?", entry[0].text):
            continue
        item = _entry(entry)
        if item.level == 88:
            stack[-1].conditions[item.name] = item.conditions["value"]
            continue
        while stack and stack[-1].level >= item.level:
            stack.pop()
        (stack[-1].children if stack else roots).append(item)
        stack.append(item)
    for root in roots:
        _place(root, 0)
    return roots
