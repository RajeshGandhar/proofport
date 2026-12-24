# Defects seen in AWS CardDemo batch programs

Seen at commit 59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e, with GnuCOBOL 3.2. **Not reported to
anyone.** Sending this on is left to the owner. Other public ports mention some of these already; see
PRIOR-ART.md. The new programs keep all of them except numbers 1 and 9, which they refuse.

| # | Program | What happens | How to see it |
|--:|---|---|---|
| 1 | CBSTM03A | The transaction table holds 51 cards of 10 transactions and nothing checks that. Three cards with 14 transactions each print 34 of 42 transactions, with return code 0. With 52 cards the program crashes | `harness/refusals.py`, `oversized_statements` |
| 2 | CBACT04C | The last account in the file never gets its interest added or its cycle totals reset. The paragraph that would do it is in an `ELSE` that cannot be reached | Any run; `docs/programs/CBACT04C.md` |
| 3 | CBACT01C | A cycle debit that is not zero is never written to the extract. The field repeats the previous account's value | Two accounts, the second with a debit |
| 4 | CBTRN03C | The last transaction's amount is counted twice in the page and grand total, and the last card gets no card total | Any run |
| 5 | CBTRN03C | `NEXT SENTENCE` leaves the whole loop, so one transaction outside the date range ends the report without totals | Any unfiltered input |
| 6 | CBTRN02C | The limit check adds up in an 11-digit field, so a very large total loses its top digit and can pass | A cycle credit near 10 billion |
| 7 | CBTRN02C | A duplicate transaction id is noticed only after the balances were changed; the job stops and leaves them changed | Two transactions with one id |
| 8 | CBTRN02C | If closing the rejects file fails, the log shows the status of the cross reference file | Injected error `CLOSE DALYREJS` |
| 9 | CBTRN02C, CBTRN03C | Reads and rewrites of some files ignore every error except "not found" | `harness/suite.py`, `UNCHECKED` |
| 10 | CBTRN02C | A new category balance record copies the unused bytes of the last one read | A new category after an existing one |
| 11 | CBACT04C | The message for a failing open of the interest rate file names the rejects file | Remove `DISCGRP` |
| 12 | Sample data | The account group is stored where the postcode belongs, so no shipped account ever uses its own interest rate; all fall back to `DEFAULT` | `vendor/carddemo/data/acctdata.txt`, columns 103 and 113 |
