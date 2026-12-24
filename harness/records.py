"""Builds input records for test cases. Independent of the layouts in modern/."""
PLUS, MINUS = "{ABCDEFGHI", "}JKLMNOPQR"


def zoned(cents, width):
    digits = str(abs(cents)).rjust(width, "0")[-width:]
    return digits[:-1] + (MINUS if cents < 0 else PLUS)[int(digits[-1])]


def fixed(text, width):
    return text.ljust(width)[:width]


def account(id, balance, limit, credit, debit, expires, group, cash=None, reissued="2025-05-20", active="Y"):
    """Amounts may be cents or an already encoded string."""
    amount = lambda v: v if isinstance(v, str) else zoned(v, 12)
    return (f"{id:011d}{active}{amount(balance)}{amount(limit)}{amount(limit if cash is None else cash)}"
            f"2014-11-20{fixed(expires, 10)}{fixed(reissued, 10)}{amount(credit)}{amount(debit)}"
            f"{fixed('A000000000', 10)}{fixed(group, 10)}").ljust(300)


def card_link(card, customer, account_id):
    return (fixed(card, 16) + f"{customer:09d}{account_id:011d}").ljust(50)


def transaction(id, card, amount, type="01", category="0001", created="", processed="",
                description="Purchase", source="POS TERM", merchant="800000000"):
    amount = amount if isinstance(amount, str) else zoned(amount, 11)
    return (fixed(id, 16) + type + category + fixed(source, 10) + fixed(description, 100) + amount
            + fixed(merchant, 9) + fixed("Corner Shop", 50) + fixed("Springfield", 50) + fixed("72112", 10)
            + fixed(card, 16) + fixed(created, 26) + fixed(processed, 26)).ljust(350)


def by_card(raw):
    """What the sort step of CREASTMT.JCL makes of a transaction."""
    return raw[262:278] + raw[:262] + raw[278:328] + " " * 22


def category_balance(account_id, type, category, balance, unused="0" * 22):
    balance = balance if isinstance(balance, str) else zoned(balance, 11)
    return f"{account_id:011d}{type}{category}{balance}{fixed(unused, 22)}"


def interest_rate(group, type, category, rate):
    rate = rate if isinstance(rate, str) else zoned(rate, 6)
    return fixed(group, 10) + type + category + rate + "0" * 28


def customer(id, first, middle, last, line1, line2, city, state="NC", country="USA", postcode="12546", score="700"):
    return (f"{id:09d}" + fixed(first, 25) + fixed(middle, 25) + fixed(last, 25) + fixed(line1, 50)
            + fixed(line2, 50) + fixed(city, 50) + fixed(state, 2) + fixed(country, 3) + fixed(postcode, 10)
            + " " * 30 + "000000000" + " " * 20 + "1980-01-01" + " " * 10 + "Y" + fixed(score, 3)).ljust(500)


def pack(records, sort_key=None):
    """Join records; with a key length, sort by it and drop later duplicates."""
    if sort_key:
        unique = {}
        for record in records:
            unique.setdefault(record[:sort_key], record)
        records = [unique[key] for key in sorted(unique)]
    return "".join(records).encode("latin-1")
