# Evidence pack

Written by `verify.py` from `results/`; do not edit. The prose parts come from `evidence/`.

| Check | What | Result | Measured |
|---|---|---|---|
| 1 | Four or more programs compile and run under pinned GnuCOBOL | PASS | 5 programs compiled and ran under cobc (GnuCOBOL) 3.2.0 |
| 2 | Inputs reach 90% of branches, or unreached ones are listed | PASS | 401 of 413 branches (97.1%), lowest program 90.9%; 12 unreached, 0 without a reason; 0 suite cases differ |
| 3 | No unexplained difference in 50,000 cases per program | PASS | 0 unexplained differences in 50,000 cases for each of 5 programs |
| 4 | The 30-day chained run ends with identical files | PASS | 0 differences in 30 nights (2024-02-10 to 2024-03-10), 1,991 transactions posted, 1,377 rejected |
| 5 | 30 planted mistakes, 95% or more caught | PASS | 30 of 30 caught (100.0%); by evidence: shipped 18, suite 27, random 30, nights 17 |
| 6 | Small functions, no global mutable state, one-page guide | PASS | longest of 172 functions is 34 lines; 0 pieces of global mutable state; guide 41 lines; 15 unit tests pass |
| + | The evidence itself can be trusted (extra, not in SPEC.md) | PASS | 0 of 300 cases change in a fresh process or with probes; 0 of 1100 refusal cases handled wrongly; 0 of 12 ignored file errors still ignored; reader tests pass |

## Allowed differences

Five, and each is narrow. D-1, D-2 and D-5 are refusals: the new program stops where the old one
goes on with damaged data. They are tested apart from the generated cases, with their own checks.
D-3 and D-4 are the only ones the comparison itself lets through.

| | Difference | Why | How it is kept narrow |
|---|---|---|---|
| D-1 | A statement batch with more than 51 cards or 10 transactions on one card is refused with code 16 | CBSTM03A writes past its table: transactions vanish from the statements without a warning, or the program crashes | Batches at the limit must match; batches over it must be refused |
| D-2 | An amount that is not digits and a sign is refused with code 16 | GnuCOBOL calculates with the garbage; a mainframe would normally stop. Matching GnuCOBOL would prove the wrong thing | The refusal names the bytes; the harness checks they are in the input and are invalid |
| D-3 | An amount of zero never carries a minus sign | GnuCOBOL copies a negative zero from the input and prints it as `-` | Only the sign byte may differ, and only where all digits are zero |
| D-4 | CBACT01C's log shows an unsigned input amount as it was read | `DISPLAY` in GnuCOBOL adds a sign to the field it prints (`findings/gnucobol.md`), and the program prints the whole record afterwards | Only in that log, only the last byte of an amount, only the same digit with a plus sign |
| D-5 | A failing file operation whose status the old program never looks at stops the job | The old program goes on with whatever is in memory | One injected error for each such operation |

Indexed files are compared as records in key order, because the new programs do not write
Berkeley DB files.

## Branch coverage of the original COBOL

401 of 413 branch outcomes are reached (97.1%). A branch outcome is one way out of an IF, EVALUATE, inline loop or INVALID KEY test, including the ways that have no code. CBSTM03A includes its helper CBSTM03B. The suite is the smallest set found by always taking the case that adds most new branches.

| Program | Branches | Reached | Cases tried | Kept in suite | With an injected file error | Different from original |
|---|--:|--:|--:|--:|--:|--:|
| CBACT01C | 46 | 45 | 744 | 11 | 6 | 0 |
| CBACT04C | 94 | 93 | 856 | 18 | 10 | 0 |
| CBSTM03A | 77 | 70 | 792 | 14 | 7 | 0 |
| CBTRN02C | 106 | 104 | 888 | 20 | 12 | 0 |
| CBTRN03C | 90 | 89 | 840 | 20 | 9 | 0 |

Every outcome that is not reached, by line in the compiled source:

| Program | Line | Decision | Outcome | Why it cannot be reached |
|---|--:|---|---|---|
| CBACT01C | 148 | `IF END-OF-FILE = 'N' PERFORM 1000-ACCTFILE-GE` | false | The loop around it already ends when END-OF-FILE is 'Y', so this inner test is never false. |
| CBACT04C | 189 | `IF END-OF-FILE = 'N' PERFORM 1000-TCATBALF-GE` | false | The loop around it already ends when END-OF-FILE is 'Y', so this inner test is never false. |
| CBSTM03A | 271 | `EVALUATE WS-FL-DD WHEN 'TRNXFILE' ALTER 8100-` | WHEN OTHER | WS-FL-DD only ever holds the five names that have a branch. |
| CBSTM03A | 291 | `IF END-OF-FILE = 'N' PERFORM 1000-XREFFILE-GE` | false | The loop around it already ends when END-OF-FILE is 'Y', so this inner test is never false. |
| CBSTM03B | 118 | `EVALUATE LK-M03B-DD WHEN 'TRNXFILE' PERFORM 1` | WHEN OTHER | CBSTM03A only passes the four names that have a branch. |
| CBSTM03B | 146 | `IF M03B-CLOSE CLOSE TRNX-FILE GO TO 1900-EXIT` | false | CBSTM03A asks each file only for operations that file handles, and close is the last one tested, so the test for close is never false. |
| CBSTM03B | 170 | `IF M03B-CLOSE CLOSE XREF-FILE GO TO 2900-EXIT` | false | CBSTM03A asks each file only for operations that file handles, and close is the last one tested, so the test for close is never false. |
| CBSTM03B | 195 | `IF M03B-CLOSE CLOSE CUST-FILE GO TO 3900-EXIT` | false | CBSTM03A asks each file only for operations that file handles, and close is the last one tested, so the test for close is never false. |
| CBSTM03B | 220 | `IF M03B-CLOSE CLOSE ACCT-FILE GO TO 4900-EXIT` | false | CBSTM03A asks each file only for operations that file handles, and close is the last one tested, so the test for close is never false. |
| CBTRN02C | 203 | `IF END-OF-FILE = 'N' PERFORM 1000-DALYTRAN-GE` | false | The loop around it already ends when END-OF-FILE is 'Y', so this inner test is never false. |
| CBTRN02C | 554 | `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD I` | invalid key | The same key was read a moment earlier and nothing deletes accounts. |
| CBTRN03C | 171 | `IF END-OF-FILE = 'N' PERFORM 1000-TRANFILE-GE` | false | The loop around it already ends when END-OF-FILE is 'Y', so this inner test is never false. |

## Generated cases

250,000 cases, 0 unexplained differences. One case is one complete run of one program on its own small files. Return code, job log and every output file are compared byte for byte.

| Program | Cases | Unexplained | Return codes seen | Cases that needed an allowed difference |
|---|--:|--:|---|---|
| CBACT01C | 50,000 | 0 | 0: 49,838, 999: 162 | D-3: 17,283, D-4: 15,527 |
| CBACT04C | 50,000 | 0 | 0: 49,162, 999: 838 | none |
| CBSTM03A | 50,000 | 0 | 0: 49,341, 998: 659 | none |
| CBTRN02C | 50,000 | 0 | 0: 9,815, 4: 39,638, 999: 547 | none |
| CBTRN03C | 50,000 | 0 | 0: 49,416, 999: 584 | D-3: 2,838 |

`harness/generate.py` makes the cases. They include amounts at and one cent around the credit limit, amounts that overflow, every sign byte, negative zero, amounts without a sign, empty, missing and unopenable files, unknown cards, accounts, groups and types, duplicate transaction ids, month ends, 29 February and blank dates, page breaks, and names with stars, double spaces and markup.

## Thirty chained nights

30 nights, 2024-02-10 to 2024-03-10, 150 program runs on each side, starting from CardDemo's own master files: 1,991 transactions posted and 1,377 rejected. 0 differences on any night in any file, log or return code. Allowed differences needed: CBTRN03C D-3 on 30 nights.

Each side keeps its own files; the sort steps between programs are written twice, in Python for the COBOL side and in `modern/src/nightly.ts` for the new side. Interest runs every night, as the brief asks for one nightly job; CardDemo's own scheduler files run it monthly. So here the cycle totals restart each night instead of growing for a month.

## Planted translation mistakes

30 of 30 caught by at least one kind of evidence. The generated cases here are the first 5,000 per program. "First at case" is the first generated case that showed the mistake.

| # | Mistake | Sample data | Suite | Generated | Nights | First at case |
|--:|---|---|---|---|---|--:|
| 1 | A transaction that lands exactly on the limit is rejected | - | - | caught | - | 81 |
| 2 | A transaction on the expiry date is rejected | - | caught | caught | - | 3 |
| 3 | The first reject reason wins instead of the last | - | caught | caught | caught | 2 |
| 4 | The limit check no longer wraps at 11 digits | - | caught | caught | - | 74 |
| 5 | Refunds are subtracted from the cycle debit instead of added | caught | caught | caught | caught | 6 |
| 6 | Expiry is checked against the processing date | - | caught | caught | caught | 2 |
| 7 | A new category total gets blank unused bytes | caught | caught | caught | caught | 5 |
| 8 | The job ends with code 0 although transactions were rejected | caught | caught | caught | caught | 2 |
| 9 | The transaction is written before the balances change | - | caught | caught | - | 246 |
| 10 | The limit check uses the balance owed instead of the cycle activity | caught | - | caught | caught | 6 |
| 11 | Interest is rounded to the nearest cent instead of cut | caught | caught | caught | caught | 1 |
| 12 | The balance is divided by 12 before the rate is applied | caught | caught | caught | caught | 4 |
| 13 | The last account is settled too (the old defect is quietly fixed) | caught | caught | caught | - | 1 |
| 14 | A group without its own rate gets no interest instead of the default rate | caught | caught | caught | caught | 1 |
| 15 | The cycle debit is not reset with the new cycle | caught | caught | caught | caught | 1 |
| 16 | Transaction numbers restart for every account | caught | caught | caught | caught | 1 |
| 17 | A rate of zero still writes a transaction of zero | caught | caught | caught | caught | 6 |
| 18 | Names are trimmed instead of cut at the first space | caught | caught | caught | caught | 1 |
| 19 | The per-card limit is off by one | - | caught | caught | - | 1 |
| 20 | HTML values are no longer cut at an asterisk | - | caught | caught | - | 1 |
| 21 | The HTML name keeps all 75 characters instead of 50 | - | caught | caught | - | 2 |
| 22 | A day without transactions prints empty statements instead of stopping | - | caught | caught | - | 356 |
| 23 | The last amount is counted once in the report totals (the old defect is quietly fixed) | caught | caught | caught | - | 2 |
| 24 | A transaction outside the range is skipped instead of ending the report | - | - | caught | - | 11 |
| 25 | A report page is one line longer | caught | caught | caught | caught | 2 |
| 26 | The last day of the range is left out | caught | caught | caught | caught | 2 |
| 27 | Packed amounts carry the unsigned sign code F instead of C | caught | caught | caught | caught | 1 |
| 28 | The extract writes the real cycle debit (the old defect is quietly fixed) | caught | caught | caught | - | 1 |
| 29 | Negative amounts ending in 0 lose their sign | caught | caught | caught | caught | 1 |
| 30 | An amount that overflows is held at the maximum instead of losing its top digits | - | caught | caught | - | 2 |

More nights are not automatically better evidence. The defects around the last account and the last transaction stay hidden there because the last shipped account expired in 2023: nothing is posted to it in these nights, so its last amount is always zero. The one shipped day is dated 2022 and does show them.

## Can the evidence itself be trusted?

Cases share a process to save time, and coverage uses a build with probes. Neither may change a result:

| Program | Cases | Changed in a fresh process | Changed by probes |
|---|--:|--:|--:|
| CBACT01C | 60 | 0 | 0 |
| CBACT04C | 60 | 0 | 0 |
| CBSTM03A | 60 | 0 | 0 |
| CBTRN02C | 60 | 0 | 0 |
| CBTRN03C | 60 | 0 | 0 |

Amounts with one or more bytes that are not digits (allowed difference D-2). A refusal counts only if the bytes it names are in the input and really are not an amount; otherwise the output must match the original:

| Program | Cases | Refused | Identical, amount not used | Handled wrongly |
|---|--:|--:|--:|--:|
| CBACT01C | 200 | 200 | 0 | 0 |
| CBACT04C | 200 | 77 | 123 | 0 |
| CBSTM03A | 200 | 191 | 9 | 0 |
| CBTRN02C | 200 | 82 | 118 | 0 |
| CBTRN03C | 200 | 186 | 14 | 0 |

Statement batches around the size of the original's table (D-1): 100 cases, 64 of them too large, 0 handled wrongly.

File errors the originals never look at (D-5). The old code is what the original ends with after the error:

| Program | Failing operation | Old code | New code |
|---|---|--:|--:|
| CBTRN02C | READ XREFFILE | 4 | 999 |
| CBTRN02C | READ ACCTFILE | 4 | 999 |
| CBTRN02C | REWRITE ACCTFILE | 4 | 999 |
| CBTRN03C | READ CARDXREF | 0 | 999 |
| CBTRN03C | READ TRANTYPE | 0 | 999 |
| CBTRN03C | READ TRANCATG | 0 | 999 |
| CBSTM03A | OPEN STMTFILE | 0 | 999 |
| CBSTM03A | OPEN HTMLFILE | 0 | 999 |
| CBSTM03A | WRITE STMTFILE | 0 | 999 |
| CBSTM03A | WRITE HTMLFILE | 0 | 999 |
| CBSTM03A | CLOSE STMTFILE | 0 | 999 |
| CBSTM03A | CLOSE HTMLFILE | 0 | 999 |

## Differences found and fixed

In the new programs:

| What was wrong | What showed it |
|---|---|
| CBACT01C: the two unused entries of the repeating record had a signed zero; the original leaves an unsigned one | Hand-written cases |
| CBACT01C: the variable-length record copied an unsigned amount as it was; the original writes it with a sign | Generated cases |
| Opening a sequential file that is a folder gave status 30; the original gives 37 | Generated cases |
| CBTRN02C: when closing the rejects file fails, the original reports the status of a different file, `0000` | Suite, injected file error |
| **A record added to an indexed file was read back at the end instead of in key order by the next program.** Ten thousand single-program cases had not shown it; the first chained night did | Chained nights |

In the harness itself, where a mistake would make the evidence worth less:

| What was wrong | What showed it |
|---|---|
| File record areas kept their content from the previous case in the same process. Programs are now unloaded between cases | Generated cases, then a run with one process per case |
| An injected error could replace "record not found", which no real error does | Suite |
| The COBOL side of the night went on after a program had stopped | Chained nights |
| The reader attached `NOT INVALID KEY` to the wrong statement, so a branch was missing | Reading the branch list |
| The clock changed hundredths of a second between two builds | Comparing the build with probes to the one without |

## What is still not shown

- **GnuCOBOL is not a mainframe.** Everything here says "same as GnuCOBOL 3.2 with `-std=ibm`". Not
  covered: EBCDIC sort order, how z/OS stops on invalid digits, compiler options such as `NUMPROC`
  and `TRUNC`, real VSAM behaviour, and the replaced routines `CEE3ABD` and `COBDATFT`.
  The next step for a real migration is to run this suite on the real system.
- **GnuCOBOL ran natively on Windows, not in Docker.** `docker/Dockerfile` was never built.
- The comparison shows that both sides agree, including on defects. It does not show that the
  business rules are right. The kept defects are in `findings/carddemo.md`.
- Volume: the generated files are small, at most a few dozen records. The new programs read whole
  files into memory; behaviour and speed with millions of records were not measured.
- Two programs running at once, record locks, and restart after a failure in the middle of a night.
- Files whose last record is cut short, and files with the wrong record length.
- Injected errors are a changed status after an operation that worked, not a real broken disk.
- The planted mistakes were chosen by the same author as the tests. They were written before any
  was run, but another person would plant different ones.
- The online part of CardDemo and the programs listed in DECISIONS.md 4.
