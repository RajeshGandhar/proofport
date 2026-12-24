"""The five jobs under test: which files each one reads and writes, and their shapes."""
from dataclasses import dataclass, field

MISSING = None          # the file does not exist
UNOPENABLE = "dir"      # a directory sits where the file should be, so any open fails


@dataclass(frozen=True)
class File:
    dd: str
    direction: str       # in, out or io
    record_length: int
    key: tuple = ()      # (offset, length) of the primary key; empty means sequential
    alternate: tuple = ()

    @property
    def indexed(self):
        return bool(self.key)

    @property
    def key_module(self):
        if not self.indexed:
            return "-"
        suffix = "A" if self.alternate else ""
        return f"KF{self.record_length}K{self.key[1]}{suffix}"


@dataclass(frozen=True)
class Job:
    program: str
    source: str
    files: tuple
    takes_parm: bool = False

    @property
    def outputs(self):
        return [f for f in self.files if f.direction != "in"]


@dataclass
class Case:
    files: dict                      # dd -> bytes, MISSING or UNOPENABLE
    parm: bytes = b""
    fault: str = ""
    tags: tuple = field(default=())


@dataclass
class Result:
    return_code: int
    sysout: bytes
    files: dict                      # dd -> bytes or None
    coverage: bytes = b""


def _acct(direction):
    return File("ACCTFILE", direction, 300, (0, 11))


JOBS = {job.program: job for job in [
    Job("CBTRN02C", "CBTRN02C.cbl", (
        File("DALYTRAN", "in", 350),
        File("XREFFILE", "in", 50, (0, 16)),
        _acct("io"),
        File("TCATBALF", "io", 50, (0, 17)),
        File("TRANFILE", "out", 350, (0, 16)),
        File("DALYREJS", "out", 430))),
    Job("CBACT04C", "CBACT04C.cbl", (
        File("TCATBALF", "in", 50, (0, 17)),
        File("XREFFILE", "in", 50, (0, 16), (25, 11)),
        File("DISCGRP", "in", 50, (0, 16)),
        _acct("io"),
        File("TRANSACT", "out", 350)), takes_parm=True),
    Job("CBSTM03A", "CBSTM03A.CBL", (
        File("TRNXFILE", "in", 350, (0, 32)),
        File("XREFFILE", "in", 50, (0, 16)),
        File("CUSTFILE", "in", 500, (0, 9)),
        _acct("in"),
        File("STMTFILE", "out", 80),
        File("HTMLFILE", "out", 100))),
    Job("CBTRN03C", "CBTRN03C.cbl", (
        File("TRANFILE", "in", 350),
        File("CARDXREF", "in", 50, (0, 16)),
        File("TRANTYPE", "in", 60, (0, 2)),
        File("TRANCATG", "in", 60, (0, 6)),
        File("DATEPARM", "in", 80),
        File("TRANREPT", "out", 133))),
    Job("CBACT01C", "CBACT01C.cbl", (
        _acct("in"),
        File("OUTFILE", "out", 107),
        File("ARRYFILE", "out", 110),
        File("VBRCFILE", "out", 80))),
]}
