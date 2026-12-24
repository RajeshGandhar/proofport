"""Generates cases. One case is one complete run of one program on its own small files.

Every case comes from a named seed, so any case can be rebuilt from its number alone.
The ordinary cases stay inside what both systems define: digits and valid signs in every
amount. Garbage amounts and oversized statement batches are generated separately, because
there the new programs refuse on purpose (see DECISIONS.md 8 and 12).

`odd` multiplies how often a case is broken outright, by a missing file or a missing
reference record. That ends the original's process, which is slow, so the large sweep
uses 1 and the small coverage suite uses more.
"""
import functools, random

from . import legacy
from .jobs import MISSING, UNOPENABLE, Case
from .records import (account, by_card, card_link, category_balance, customer, interest_rate, pack,
                      transaction, zoned)

DATA = legacy.VENDOR / "data"
DATES = ["2023-12-31", "2024-01-01", "2024-01-31", "2024-02-28", "2024-02-29", "2024-03-01",
         "2024-04-30", "2024-12-31", "2025-02-28", "0000-00-00", "9999-12-31", "          "]
GROUPS = ["A000000000", "DEFAULT", "ZEROAPR", "PLATINUM", ""]
WORDS = ["Ann", "Bo Lee", "O'Hara", "", " Leading", "Two  Gaps", "Star*Light", "<b>Bold</b>", "Zoë",
         "Averyveryverylongsinglename", "X", "a" * 60, "Rock & Roll"]


@functools.lru_cache(None)
def reference(name, width):
    """A CardDemo reference file as fixed-length records."""
    lines = (DATA / name).read_bytes().decode("latin-1").replace("\r", "").split("\n")
    return tuple(line.ljust(width)[:width] for line in lines if line)


TYPES = tuple(sorted({(r[:2], r[2:6]) for r in reference("trancatg.txt", 60)}))


def clock(rng):
    year, month, day = rng.choice([(2023, 12, 31), (2024, 1, 1), (2024, 1, 31), (2024, 2, 29), (2024, 3, 1),
                                   (2024, 4, 30), (2025, 2, 28), (2026, 7, rng.randint(1, 31))])
    return legacy.clock_text(year, month, day, rng.randrange(24), rng.randrange(60), rng.randrange(60),
                             rng.randrange(100))


def amount(rng, width):
    """An amount in cents, or an unusual but valid encoding of one, `width` digits wide."""
    top = 10 ** width - 1
    pick = rng.random()
    if pick < 0.45:
        return rng.randint(-50_000, 200_000)
    if pick < 0.60:
        return rng.choice([0, 1, -1, 9, -9, 10, -10, 99, 100, -100])
    if pick < 0.72:
        return rng.choice([top, -top, top - 1, 1 - top, top // 2, -(top // 2), 10 ** (width - 1), 10 ** (width - 2)])
    if pick < 0.80:
        return rng.randint(-top, top)
    if pick < 0.85:
        return "0" * (width - 1) + "}"                                    # negative zero
    if pick < 0.92:
        return str(rng.randint(0, 200_000)).rjust(width, "0")             # no sign at all
    return rng.randint(-5_000_000, 5_000_000)


def cents(value):
    return value if isinstance(value, int) else 0 if value.endswith("}") else int(value)


def timestamp(rng, date=None):
    return f"{date or rng.choice(DATES)} {rng.randrange(24):02d}:{rng.randrange(60):02d}:00.000000"


def make_accounts(rng, count):
    accounts = []
    for number in range(1, count + 1):
        limit = rng.choice([0, 100, 100_000, 500_000, 10 ** 12 - 1, rng.randint(0, 2_000_000)])
        accounts.append(account(number * rng.choice([1, 1, 7]), amount(rng, 12), limit,
                                amount(rng, 12) if rng.random() < 0.4 else rng.randint(0, 200_000),
                                amount(rng, 12) if rng.random() < 0.4 else -rng.randint(0, 50_000),
                                rng.choice(DATES), rng.choice(GROUPS), amount(rng, 12), rng.choice(DATES),
                                rng.choice("YN ")))
    return accounts


def card_number(rng, number):
    return rng.choice(["4000{:012d}", "9{:015d}", "CARD{}"]).format(number)


def make_links(rng, accounts, extra=0.1):
    """One card per account, sometimes two, sometimes one that leads nowhere."""
    links = []
    for index, record in enumerate(accounts):
        for copy in range(rng.choice([1, 1, 1, 2])):
            links.append(card_link(card_number(rng, index * 10 + copy), rng.randint(1, 4), int(record[:11])))
    if rng.random() < extra:
        links.append(card_link(card_number(rng, 777), 1, 99_999_999_999))
    return links


def spoil_files(rng, case, job_files, chance):
    """Now and then a file is missing or cannot be opened."""
    if rng.random() < chance:
        file = rng.choice(job_files)
        case.files[file] = rng.choice([MISSING, UNOPENABLE])
    return case


def posting(rng, odd=1):
    accounts = make_accounts(rng, rng.choice([0, 1, 1, 2, 3, 4]))
    links = make_links(rng, accounts, extra=0.2)
    cards = [l[:16] for l in links] or [card_number(rng, 1)]
    kinds = rng.sample(TYPES, 3)
    balances = [category_balance(int(a[:11]), *rng.choice(kinds), amount(rng, 11),
                                 rng.choice(["0" * 22, " " * 22, f"note {rng.randrange(99)}"]))
                for a in accounts for _ in range(rng.choice([0, 1, 2]))]
    daily = []
    for number in range(rng.choice([0, 1, 2, 3, 4, 6, 8])):
        type, category = rng.choice(kinds)
        value = amount(rng, 11)
        if rng.random() < 0.25 and accounts:                             # land exactly on or around the limit
            a = rng.choice(accounts)
            value = _headroom(a) + rng.choice([-1, 0, 1])
            value = max(-(10 ** 11 - 1), min(10 ** 11 - 1, value))
        id = f"T{number:06d}" if rng.random() > 0.02 else "T000000"
        daily.append(transaction(id, rng.choice(cards) if rng.random() > 0.08 else "0000", value, type, category,
                                 timestamp(rng), rng.choice(["", timestamp(rng)]), rng.choice(WORDS),
                                 rng.choice(["POS TERM", "OPERATOR", ""]), rng.choice(["800000000", "", "00000000A"])))
    case = Case({"DALYTRAN": pack(daily), "XREFFILE": pack(links, 16), "ACCTFILE": pack(accounts, 11),
                 "TCATBALF": pack(balances, 17)})
    return spoil_files(rng, case, ["DALYTRAN", "XREFFILE", "ACCTFILE", "TCATBALF", "TRANFILE", "DALYREJS"], 0.006 * odd)


def _headroom(record):
    def value(text):
        last = text[-1]
        sign = -1 if last in "}JKLMNOPQR" else 1
        digit = "}JKLMNOPQR".find(last) if sign < 0 else "{ABCDEFGHI".find(last)
        return sign * int(text[:-1] + (last if last.isdigit() else str(digit)))
    return value(record[24:36]) - value(record[78:90]) + value(record[90:102])


def interest(rng, odd=1):
    accounts = make_accounts(rng, rng.choice([0, 1, 2, 3, 4]))
    kinds = rng.sample(TYPES, 3)
    balances = [category_balance(int(a[:11]), *kind, amount(rng, 11)) for a in accounts for kind in kinds
                if rng.random() < 0.7]
    rates = []
    for group in GROUPS:
        if group == "PLATINUM":
            continue
        for kind in kinds:
            if rng.random() < (1 - 0.005 * odd if group == "DEFAULT" else 0.75):
                rates.append(interest_rate(group, *kind, rng.choice(
                    [0, 150, 250, 1500, 1999, -150, 999_999, 1, 33, rng.randint(0, 3000), "00015}", "000150"])))
    links = make_links(rng, accounts)
    if rng.random() < 0.006 * odd and accounts:
        (accounts if rng.random() < 0.5 else links).pop()
    parm = rng.choice(["2024-02-29", "2024-03-31", "2022071800", "          "])
    case = Case({"TCATBALF": pack(balances, 17), "XREFFILE": pack(links, 16), "DISCGRP": pack(rates, 16),
                 "ACCTFILE": pack(accounts, 11)}, parm=parm.encode())
    return spoil_files(rng, case, ["TCATBALF", "XREFFILE", "DISCGRP", "ACCTFILE", "TRANSACT"], 0.006 * odd)


def make_customers(rng, count):
    word = lambda: rng.choice(WORDS)
    return [customer(n, word(), word(), word(), word(), word(), word(), rng.choice(["NC", "", "N"]),
                     rng.choice(["USA", "IN", ""]), rng.choice(["12546", "", "1 2"]), f"{rng.randrange(1000):03d}")
            for n in range(1, count + 1)]


def statements(rng, odd=1):
    many = rng.random() < 0.01
    accounts = make_accounts(rng, 51 if many else rng.choice([1, 1, 2, 3]))
    links = [card_link(f"4{index:015d}", 1 + index % 4, int(a[:11])) for index, a in enumerate(accounts)]
    trans = []
    for link in links:
        for n in range(1 if many else rng.choice([0, 1, 1, 2, 3, 10])):
            trans.append(by_card(transaction(f"T{n:05d}{rng.choice(['', '*x'])}", link[:16], amount(rng, 11),
                                             description=rng.choice(WORDS + ["Int. for a/c 1".ljust(100, "\0")]))))
    if rng.random() < 0.2:                                               # a card that gets no statement
        trans.append(by_card(transaction("T9", rng.choice(["3999", "9999"]), amount(rng, 11))))
        trans = trans[-51:] if many else trans
    if not trans and rng.random() > 0.05:
        trans.append(by_card(transaction("T1", links[0][:16], amount(rng, 11))))
    if rng.random() < 0.004 * odd:
        accounts.pop()
    case = Case({"TRNXFILE": pack(trans, 32), "XREFFILE": pack(links, 16),
                 "CUSTFILE": pack(make_customers(rng, 3 if rng.random() < 0.004 * odd else 4), 9),
                 "ACCTFILE": pack(accounts, 11)})
    return spoil_files(rng, case, ["TRNXFILE", "XREFFILE", "CUSTFILE", "ACCTFILE"], 0.006 * odd)


def report(rng, odd=1):
    accounts = make_accounts(rng, rng.choice([1, 2, 3]))
    links = make_links(rng, accounts, extra=0)
    first, last = sorted(rng.sample(DATES[:9], 2))
    inside = [d for d in DATES if first <= d <= last]
    trans = []
    for n in range(rng.choice([0, 1, 2, 3, 5, 9, 16, 30])):
        type, category = rng.choice(TYPES) if rng.random() > 0.0004 * odd else rng.choice([("99", "0001"), ("01", "9999")])
        card = rng.choice(links)[:16] if rng.random() > 0.0004 * odd else "0000"
        date = rng.choice(inside) if rng.random() > 0.01 else rng.choice(DATES)
        trans.append(transaction(f"T{n:06d}", card, amount(rng, 11), type, category, timestamp(rng),
                                 timestamp(rng, date), rng.choice(WORDS), rng.choice(["POS TERM", "System", ""])))
    trans.sort(key=lambda t: t[262:278])
    dates = "" if rng.random() < 0.02 else f"{first} {last}".ljust(80)
    case = Case({"TRANFILE": pack(trans), "CARDXREF": pack(links, 16),
                 "TRANTYPE": pack(reference("trantype.txt", 60), 2),
                 "TRANCATG": pack(reference("trancatg.txt", 60), 6), "DATEPARM": dates.encode()})
    return spoil_files(rng, case, ["TRANFILE", "CARDXREF", "TRANTYPE", "TRANCATG", "DATEPARM", "TRANREPT"], 0.006 * odd)


def extract(rng, odd=1):
    accounts = make_accounts(rng, rng.choice([0, 1, 2, 3, 5]))
    if rng.random() < 0.6:                                               # zero debits switch the odd field on
        accounts = [a[:90] + rng.choice([zoned(0, 12), "0" * 11 + "}", a[90:102]]) + a[102:] for a in accounts]
    case = Case({"ACCTFILE": pack(accounts, 11)})
    return spoil_files(rng, case, ["ACCTFILE", "OUTFILE", "ARRYFILE", "VBRCFILE"], 0.006 * odd)


GENERATORS = {"CBTRN02C": posting, "CBACT04C": interest, "CBSTM03A": statements,
              "CBTRN03C": report, "CBACT01C": extract}


def batch(program, seed, number, size):
    """Batch `number` of a sweep: the clock it runs under and its cases."""
    rng = random.Random(f"{seed}/{program}/{number}")
    return clock(rng), [GENERATORS[program](rng) for _ in range(size)]
