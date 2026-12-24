"""Byte-for-byte comparison of the two results of one case."""
import re


def first_difference(old, new, context=24):
    if old is None or new is None:
        return f"old {'missing' if old is None else f'{len(old)} bytes'}, new {'missing' if new is None else f'{len(new)} bytes'}"
    at = next((i for i, (a, b) in enumerate(zip(old, new)) if a != b), min(len(old), len(new)))
    start = max(0, at - context)
    return (f"lengths {len(old)} and {len(new)}, first at byte {at}: "
            f"old {old[start:at + context]!r}, new {new[start:at + context]!r}")


def differences(old, new):
    """Everything that differs, as (what, detail). Empty means identical."""
    found = []
    if old.return_code != new.return_code:
        found.append(("return code", f"old {old.return_code}, new {new.return_code}"))
    if old.sysout != new.sysout:
        found.append(("job log", first_difference(old.sysout, new.sysout)))
    for name, content in old.files.items():
        if content != new.files[name]:
            found.append((name, first_difference(content, new.files[name])))
    return found


# Allowed difference D-3 (DECISIONS.md 12): an amount of zero that carries a minus sign.
# (old byte, new byte): what must surround the byte in BOTH outputs.
NEGATIVE_ZERO = {
    (b"}", b"{"): (rb"0{5,11}$", rb""),                 # stored:   00000000000}
    (b"-", b"+"): (rb"0{11,12}$", rb"\n"),              # job log:  000000000000-
    (b"-", b" "): (rb"0{0,9} *\.00$", rb""),            # statement: .00-
    (b" ", b"+"): (rb"\.\.$", rb" {14}"),               # report total: blank, no plus
}


# Allowed difference D-4: DISPLAY in GnuCOBOL adds a sign to the unsigned amount it prints
# (findings/gnucobol.md), and CBACT01C prints the whole record afterwards.
SIGN_ADDED = {(bytes([letter]), str(digit).encode()): (rb"[0-9]{11}$", rb"")
              for digit, letter in enumerate(b"{ABCDEFGHI")}


def explained(old, new, allowed):
    """True if every differing byte is one of the allowed pairs, in its allowed surroundings."""
    if old is None or new is None or len(old) != len(new):
        return False
    for at in (i for i, (a, b) in enumerate(zip(old, new)) if a != b):
        before, after = allowed.get((old[at:at + 1], new[at:at + 1]), (None, None))
        if before is None or not re.search(before, old[max(0, at - 16):at]) or not re.match(after, old[at + 1:at + 16]):
            return False
    return True


def compare(program, old, new):
    """(unexplained differences, names of the allowed differences that were needed)."""
    pairs = {"job log": (old.sysout, new.sysout), **{n: (c, new.files[n]) for n, c in old.files.items()}}
    unexplained, used = [], set()
    for what, detail in differences(old, new):
        logs_input = (program, what) == ("CBACT01C", "job log")
        if what == "return code":
            unexplained.append((what, detail))
        elif explained(*pairs[what], NEGATIVE_ZERO):
            used.add("D-3")
        elif logs_input and explained(*pairs[what], {**NEGATIVE_ZERO, **SIGN_ADDED}):
            used.add("D-4")
        else:
            unexplained.append((what, detail))
    return unexplained, used
