"""Thirty planted translation mistakes, each a small edit to a copy of modern/src.

The list was written before any of them was run, and is not trimmed to what gets caught.
Each entry: (what a person translating this COBOL might get wrong, file, old text, new text).
"""
import pathlib, shutil

from .modern import SOURCE

POST, INTEREST = "jobs/postTransactions.ts", "jobs/calculateInterest.ts"
STATEMENT, HTML = "jobs/createStatements.ts", "jobs/statementHtml.ts"
REPORT, EXTRACT = "jobs/transactionReport.ts", "jobs/extractAccounts.ts"
MONEY, CODEC = "lib/money.ts", "lib/amountCodec.ts"

MISTAKES = [
    ("A transaction that lands exactly on the limit is rejected", POST,
     "account.creditLimit >= cycleTotal", "account.creditLimit > cycleTotal"),
    ("A transaction on the expiry date is rejected", POST,
     "account.expiresOn >= transaction", "account.expiresOn > transaction"),
    ("The first reject reason wins instead of the last", POST,
     "? earlier : EXPIRED", "? earlier : earlier ?? EXPIRED"),
    ("The limit check no longer wraps at 11 digits", POST,
     "fitDigits(account.cycleCredit - account.cycleDebit + transaction.amount, 11)",
     "account.cycleCredit - account.cycleDebit + transaction.amount"),
    ("Refunds are subtracted from the cycle debit instead of added", POST,
     "account.cycleDebit + amount", "account.cycleDebit - amount"),
    ("Expiry is checked against the processing date", POST,
     "transaction.createdAt.slice(0, 10)", "transaction.processedAt.slice(0, 10)"),
    ("A new category total gets blank unused bytes", POST,
     "const unused = this.#unusedBytes;", "const unused = '';"),
    ("The job ends with code 0 although transactions were rejected", POST,
     "return rejected > 0 ? SOME_REJECTED : 0;", "return 0;"),
    ("The transaction is written before the balances change", POST,
     """      categories.add(decision.link.accountId, transaction);
      files.accounts.rewrite(applyToAccount(decision.account, transaction).raw);
      files.posted.write(stampPosted(transaction, job.timestamp).raw);""",
     """      files.posted.write(stampPosted(transaction, job.timestamp).raw);
      categories.add(decision.link.accountId, transaction);
      files.accounts.rewrite(applyToAccount(decision.account, transaction).raw);"""),
    ("The limit check uses the balance owed instead of the cycle activity", POST,
     "account.cycleCredit - account.cycleDebit + transaction.amount", "account.balance + transaction.amount"),
    ("Interest is rounded to the nearest cent instead of cut", MONEY,
     "return (balance * yearlyRate) / 120_000n;",
     "const exact = balance * yearlyRate; return (exact + (exact < 0n ? -60_000n : 60_000n)) / 120_000n;"),
    ("The balance is divided by 12 before the rate is applied", MONEY,
     "(balance * yearlyRate) / 120_000n", "((balance / 12n) * yearlyRate) / 10_000n"),
    ("The last account is settled too (the old defect is quietly fixed)", INTEREST,
     "  Object.values(files).forEach((file) => file.close());",
     "  if (current) settle(current, files.accounts);\n  Object.values(files).forEach((file) => file.close());"),
    ("A group without its own rate gets no interest instead of the default rate", INTEREST,
     "  if (fallback === undefined) throw stopOnFileError('ERROR READING DEFAULT DISCLOSURE GROUP', NOT_FOUND);\n"
     "  return interestRateLayout.parse(fallback).yearlyRate;",
     "  if (fallback === undefined) throw stopOnFileError('ERROR READING DEFAULT DISCLOSURE GROUP', NOT_FOUND);\n"
     "  return 0n;"),
    ("The cycle debit is not reset with the new cycle", INTEREST,
     "cycleCredit: 0n, cycleDebit: 0n }", "cycleCredit: 0n }"),
    ("Transaction numbers restart for every account", INTEREST,
     "      current = openAccount(total.accountId, files, job);",
     "      current = openAccount(total.accountId, files, job);\n      sequence = 0;"),
    ("A rate of zero still writes a transaction of zero", INTEREST,
     "    if (rate === 0n) continue;\n", ""),
    ("Names are trimmed instead of cut at the first space", STATEMENT,
     "value.split(' ', 1)[0]!", "value.trimEnd()"),
    ("The per-card limit is off by one", STATEMENT,
     "MAX_TRANSACTIONS_PER_CARD = 10", "MAX_TRANSACTIONS_PER_CARD = 9"),
    ("HTML values are no longer cut at an asterisk", HTML,
     "value.split('*', 1)[0]", "value"),
    ("The HTML name keeps all 75 characters instead of 50", HTML,
     "name.slice(0, 50)", "name"),
    ("A day without transactions prints empty statements instead of stopping", STATEMENT,
     "  if (byCard.size === 0) throw failure('ERROR READING TRNXFILE', '10');\n", ""),
    ("The last amount is counted once in the report totals (the old defect is quietly fixed)", REPORT,
     "    this.#addAmount(lastAmount);\n", ""),
    ("A transaction outside the range is skipped instead of ending the report", REPORT,
     "    if (!inRange(transaction)) return;", "    if (!inRange(transaction)) continue;"),
    ("A report page is one line longer", REPORT,
     "LINES_PER_PAGE = 20", "LINES_PER_PAGE = 21"),
    ("The last day of the range is left out", REPORT,
     "day <= range.to", "day < range.to"),
    ("Packed amounts carry the unsigned sign code F instead of C", CODEC,
     "(value < 0n ? 'd' : 'c')", "(value < 0n ? 'd' : 'f')"),
    ("The extract writes the real cycle debit (the old defect is quietly fixed)", EXTRACT,
     "    files.flat.write(",
     "    if (account.cycleDebit !== 0n) debitBytes = accountExtractLayout.fields.cycleDebit.encode(account.cycleDebit);\n"
     "    files.flat.write("),
    ("Negative amounts ending in 0 lose their sign", CODEC,
     "const MINUS = '}JKLMNOPQR';\n", "const MINUS = '}JKLMNOPQR';\nconst MINUS_OUT = '{JKLMNOPQR';\n"),
    ("An amount that overflows is held at the maximum instead of losing its top digits", MONEY,
     "  return value % 10n ** BigInt(digits);",
     "  const top = 10n ** BigInt(digits) - 1n;\n  return value > top ? top : value < -top ? -top : value;"),
]
# The sign mistake needs a second edit in the same file, where the table is used for writing.
SECOND_EDITS = {"Negative amounts ending in 0 lose their sign":
                ("digits.slice(0, -1) + (value < 0n ? MINUS : PLUS)", "digits.slice(0, -1) + (value < 0n ? MINUS_OUT : PLUS)")}
AFFECTS = {POST: ("CBTRN02C",), INTEREST: ("CBACT04C",), STATEMENT: ("CBSTM03A",), HTML: ("CBSTM03A",),
           REPORT: ("CBTRN03C",), EXTRACT: ("CBACT01C",)}
EVERY_PROGRAM = ("CBTRN02C", "CBACT04C", "CBSTM03A", "CBTRN03C", "CBACT01C")


def plant(number, folder):
    """Write a copy of modern/src with mistake `number` in it; returns (source folder, programs to check)."""
    name, file, old, new = MISTAKES[number]
    source = pathlib.Path(folder) / f"mistake{number + 1:02d}" / "src"
    shutil.copytree(SOURCE, source)
    path = source / file
    text = path.read_text(encoding="utf8")
    for before, after in [(old, new), *([SECOND_EDITS[name]] if name in SECOND_EDITS else [])]:
        if text.count(before) != 1:
            raise RuntimeError(f"mistake {number + 1} matches {text.count(before)} places in {file}")
        text = text.replace(before, after)
    path.write_text(text, encoding="utf8", newline="\n")
    return source, AFFECTS.get(file, EVERY_PROGRAM)
