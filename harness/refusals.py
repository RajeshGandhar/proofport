"""The inputs where the new programs refuse on purpose. Each case must either be refused for a
reason this file can confirm from the input itself, or match the original byte for byte."""
import random, re

from . import generate, legacy, modern
from .compare import compare
from .jobs import JOBS
from .records import by_card, card_link, pack, transaction
from .suite import CLOCK, UNCHECKED, file_operations

REFUSED, STOPPED = 16, (998, 999)
VALID_AMOUNT = re.compile(rb"[0-9]+[0-9{A-I}J-R]")
# (file, record length, where its amounts are) for every amount the programs read.
ACCOUNT = [(12, 12), (24, 12), (36, 12), (78, 12), (90, 12)]
AMOUNTS = {
    "CBTRN02C": [("DALYTRAN", 350, [(132, 11)]), ("ACCTFILE", 300, ACCOUNT), ("TCATBALF", 50, [(17, 11)])],
    "CBACT04C": [("TCATBALF", 50, [(17, 11)]), ("DISCGRP", 50, [(16, 6)]), ("ACCTFILE", 300, ACCOUNT)],
    "CBSTM03A": [("TRNXFILE", 350, [(148, 11)]), ("ACCTFILE", 300, ACCOUNT[:1])],
    "CBTRN03C": [("TRANFILE", 350, [(132, 11)])],
    "CBACT01C": [("ACCTFILE", 300, ACCOUNT)],
}
GARBAGE = [b" ", b"\0", b".", b"-", b"a", b"\xff", b"/", b"S"]


def spoil_one_amount(rng, program, case):
    """Put a byte that is no digit into one amount; returns False if the case has none."""
    usable = [(f, length, spots) for f, length, spots in AMOUNTS[program] if isinstance(case.files[f], bytes)
              and case.files[f]]
    if not usable:
        return False
    file, length, spots = rng.choice(usable)
    data = bytearray(case.files[file])
    start, width = rng.choice(spots)
    at = rng.randrange(len(data) // length) * length + start
    if rng.random() < 0.3:
        data[at:at + width] = b" " * width                               # a field nobody filled in
    else:
        data[at + rng.randrange(width)] = rng.choice(GARBAGE)[0]
    case.files[file] = bytes(data)
    return True


def invalid_amounts(program, count):
    """How many cases were refused, matched, and handled wrongly."""
    rng = random.Random(f"invalid/{program}")
    cases = []
    while len(cases) < count:
        case = generate.GENERATORS[program](rng)
        if spoil_one_amount(rng, program, case):
            cases.append(case)
    old, new = _both(program, cases)
    refused, matched, wrong = 0, 0, []
    for index, (case, a, b) in enumerate(zip(cases, old, new)):
        if b.return_code == REFUSED:
            if _really_invalid(case, b.sysout):
                refused += 1
            else:
                wrong.append((index, b.sysout[-120:].decode("latin1")))
        elif compare(program, a, b)[0]:
            wrong.append((index, compare(program, a, b)[0][0][1]))
        else:
            matched += 1
    return {"cases": count, "refused": refused, "identical": matched, "wrong": wrong}


def _really_invalid(case, log):
    """The refusal names the bytes; they must be in the input, and must not be an amount."""
    named = re.search(rb"JOB REFUSED: INVALID AMOUNT IN \w+\.\w+: ([0-9a-f]+)\n$", log)
    if not named:
        return False
    content = bytes.fromhex(named.group(1).decode())
    return not VALID_AMOUNT.fullmatch(content) and any(
        isinstance(data, bytes) and content in data for data in case.files.values())


def oversized_statements(count):
    """More cards or more transactions per card than the original's table holds."""
    rng = random.Random("oversized")
    cases, expected = [], []
    while len(cases) < count:
        cards, each = rng.choice([(51, 1), (52, 1), (60, 1), (1, 10), (1, 11), (3, 14)])
        case = generate.statements(rng)
        account_id = int(case.files["ACCTFILE"][:11]) if isinstance(case.files["ACCTFILE"], bytes) else 0
        if not account_id or not all(isinstance(data, bytes) for data in case.files.values()):
            continue
        links = [card_link(f"5{n:015d}", 1, account_id) for n in range(cards)]
        case.files["XREFFILE"] = pack(links, 16)
        case.files["TRNXFILE"] = pack([by_card(transaction(f"T{n:05d}", link[:16], 100 + n))
                                       for link in links for n in range(each)], 32)
        cases.append(case)
        expected.append(cards > 51 or each > 10)
    old, new = _both("CBSTM03A", cases)
    wrong, damaged, old_codes = [], 0, {}
    for index, (too_big, a, b) in enumerate(zip(expected, old, new)):
        refused = b.return_code == REFUSED and b"JOB REFUSED: MORE THAN" in b.sysout
        damaged += too_big
        if too_big:
            old_codes[str(a.return_code)] = old_codes.get(str(a.return_code), 0) + 1
        if too_big != refused or (not too_big and compare("CBSTM03A", a, b)[0]):
            wrong.append((index, too_big, a.return_code, b.return_code))
    return {"cases": count, "over_capacity": damaged, "original_codes_over_capacity": old_codes, "wrong": wrong}


def unchecked_failures():
    """File errors the originals never look at: the new programs must stop."""
    outcome = []
    for program, operations in UNCHECKED.items():
        rng = random.Random(f"unchecked/{program}")
        case = next(c for c in iter(lambda: generate.GENERATORS[program](rng), None)
                    if modern.run(JOBS[program], [c], CLOCK)[0].return_code in (0, 4)
                    and all(isinstance(d, bytes) and d for d in c.files.values()))
        for operation in operations:
            case.fault = f"{operation} 1 30"
            old, new = _both(program, [case], variant="probed")
            outcome.append({"program": program, "operation": operation, "old_code": old[0].return_code,
                            "new_code": new[0].return_code})
    return outcome


def unchecked_list_is_right():
    """Every operation listed as unchecked exists in the program or has no status field at all."""
    return {p: [o for o in UNCHECKED[p] if o not in file_operations(p)] for p in UNCHECKED}


def _both(program, cases, variant="clean"):
    return legacy.run(JOBS[program], cases, CLOCK, variant), modern.run(JOBS[program], cases, CLOCK)
