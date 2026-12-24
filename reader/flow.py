"""Procedure division: statements, decisions and paragraph-level control flow."""
from dataclasses import dataclass, field

VERBS = {"MOVE", "ADD", "SUBTRACT", "MULTIPLY", "DIVIDE", "COMPUTE", "IF", "EVALUATE", "PERFORM",
         "READ", "WRITE", "REWRITE", "OPEN", "CLOSE", "DISPLAY", "CALL", "GO", "GOBACK", "EXIT",
         "STRING", "INITIALIZE", "SET", "ALTER", "CONTINUE", "NEXT", "STOP"}
STOPPERS = {"ELSE", "WHEN", "INVALID", "NOT", "END-IF", "END-EVALUATE", "END-PERFORM",
            "END-READ", "END-REWRITE", "END-WRITE"}
SCOPED = {"READ": "END-READ", "WRITE": "END-WRITE", "REWRITE": "END-REWRITE", "STRING": "END-STRING"}

FILE_VERBS = {"READ", "WRITE", "REWRITE"}


@dataclass
class Branch:
    """One outcome of a decision. `probe_at` is the token index a probe goes in front of."""
    decision: str
    outcome: str
    line: int
    paragraph: str
    probe_at: int
    wrap: tuple = ("", "")      # text needed around the probe when the source has no such arm


@dataclass
class Statement:
    verb: str
    start: int
    end: int = 0                # token index just after the statement
    bodies: list = field(default_factory=list)


@dataclass
class Paragraph:
    name: str
    start: int
    statements: list = field(default_factory=list)
    end: int = 0


class Parser:
    def __init__(self, tokens, start):
        self.t = tokens
        self.i = start
        self.branches = []
        self.paragraphs = []
        self.paragraph = Paragraph("(entry)", start)

    def word(self, ahead=0):
        at = self.i + ahead
        return self.t[at].upper if at < len(self.t) and self.t[at].kind != "literal" else ""

    def parse(self):
        self.paragraphs.append(self.paragraph)
        while self.i < len(self.t):
            if self._at_paragraph():
                self.paragraph.end = self.i
                self.paragraph = Paragraph(self.word(), self.i)
                self.paragraphs.append(self.paragraph)
                self.i += 2
            else:
                self.paragraph.statements += self.body()
                if self.i < len(self.t) and self.t[self.i].kind == "period":
                    self.i += 1
        self.paragraph.end = self.i
        return self

    def _at_paragraph(self):
        return (self.t[self.i].column < 11 and self.i + 1 < len(self.t)
                and self.t[self.i + 1].kind == "period" and self.word() not in VERBS)

    def body(self):
        found = []
        while self.i < len(self.t) and self.t[self.i].kind != "period" and self.word() not in STOPPERS:
            found.append(self.statement())
        return found

    def statement(self):
        s = Statement(self.word(), self.i)
        if s.verb not in VERBS:
            raise SyntaxError(f"line {self.t[self.i].line + 1}: unexpected {self.t[self.i].text}")
        self.i += 1
        handler = {"IF": self._if, "EVALUATE": self._evaluate, "PERFORM": self._perform}.get(s.verb)
        if handler:
            handler(s)
        else:
            self._simple(s)
        s.end = self.i
        return s

    def _skip_to_verb(self):
        while self.word() not in VERBS and self.t[self.i].kind != "period":
            self.i += 1

    def _branch(self, s, outcome, probe_at, wrap=("", "")):
        last = min(probe_at, s.start + 12)
        text = " ".join(t.text for t in self.t[s.start:last])
        self.branches.append(Branch(text, outcome, self.t[s.start].line + 1, self.paragraph.name, probe_at, wrap))

    def _if(self, s):
        self._skip_to_verb()
        self._branch(s, "true", self.i)
        s.bodies.append(self.body())
        if self.word() == "ELSE":
            self.i += 1
            self._branch(s, "false", self.i)
            s.bodies.append(self.body())
        else:
            self._branch(s, "false", self.i, ("ELSE", ""))
        if self.word() == "END-IF":
            self.i += 1

    def _evaluate(self, s):
        while self.word() != "WHEN":
            self.i += 1
        other = False
        while self.word() == "WHEN":
            label = self.i + 1
            while self.word() == "WHEN":
                other |= self.word(1) == "OTHER"
                self.i += 1
                self._skip_to_verb()
            self._branch(s, "WHEN " + " ".join(t.text for t in self.t[label:self.i]), self.i)
            s.bodies.append(self.body())
        if not other:
            self._branch(s, "no WHEN matched", self.i, ("WHEN OTHER", ""))
        if self.word() == "END-EVALUATE":
            self.i += 1

    def _perform(self, s):
        if self.word() not in ("UNTIL", "VARYING"):
            self.i += 1
            if self.word() == "THRU":
                self.i += 2
            return
        self._skip_to_verb()
        self._branch(s, "loop body runs", self.i)
        s.bodies.append(self.body())
        self.i += 1                                     # END-PERFORM
        self._branch(s, "loop ends", self.i)

    def _simple(self, s):
        closer = SCOPED.get(s.verb)
        invalid = not_invalid = False
        while self.t[self.i].kind != "period" and self.word() not in VERBS:
            if s.verb not in FILE_VERBS and self._at_stopper():
                return
            if closer and self.word() == closer:
                if invalid and not not_invalid:
                    self._branch(s, "key found", self.i, ("NOT INVALID KEY", ""))
                self.i += 1
                return
            if self.word() == "NOT" and self.word(1) == "INVALID":
                self.i += 3
                not_invalid = True
                self._branch(s, "key found", self.i)
                s.bodies.append(self.body())
            elif self.word() == "INVALID":
                self.i += 2
                invalid = True
                self._branch(s, "invalid key", self.i)
                s.bodies.append(self.body())
            elif self._at_stopper():
                return
            else:
                self.i += 1

    def _at_stopper(self):
        if self.word() == "NOT":
            return self.word(1) == "INVALID"
        return self.word() in STOPPERS

    def text(self, s):
        return " ".join(t.text for t in self.t[s.start:s.end])


def walk(statements):
    for s in statements:
        yield s
        for body in s.bodies:
            yield from walk(body)


def edges(parser):
    """Paragraph-level control flow: who performs, jumps to or calls whom."""
    found = []
    for p in parser.paragraphs:
        for s in walk(p.statements):
            words = [t.upper for t in parser.t[s.start:s.end]]
            if s.verb == "PERFORM" and not s.bodies:
                found.append((p.name, "perform", words[1]))
            elif s.verb == "GO":
                found.append((p.name, "go to", words[2]))
            elif s.verb == "ALTER":
                found.append((p.name, "alters " + words[1] + " to", words[-1]))
            elif s.verb == "CALL":
                found.append((p.name, "call", words[1].strip("'")))
            elif s.verb == "NEXT":
                found.append((p.name, "next sentence", "after the next period"))
    return sorted(set(found))
