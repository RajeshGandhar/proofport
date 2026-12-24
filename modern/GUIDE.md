# Guide to the new code

Five batch jobs that together make up one night. TypeScript, run directly by Node, no runtime
dependencies.

| Job | Old name | Reads | Writes |
|---|---|---|---|
| `jobs/postTransactions.ts` | CBTRN02C | the day's card transactions | posted transactions, rejects, new balances |
| `jobs/calculateInterest.ts` | CBACT04C | balance per account and category, rates | interest transactions, new balances |
| `jobs/createStatements.ts` | CBSTM03A | transactions by card, customers, accounts | statements as text and HTML |
| `jobs/transactionReport.ts` | CBTRN03C | transactions of a date range | report with page and card totals |
| `jobs/extractAccounts.ts` | CBACT01C | accounts | three extract files for other systems |

`nightly.ts` runs them in order, sorts files in between, and says which shared file each job uses.
`cli.ts` is the command line.

## How a job is built

A job is a function `(job: Job) => exit code`. `Job` has everything it may touch: the files, the
clock, the parameter and the log. So a test gives it files in memory and a fixed clock.

- **Records** (`records/index.ts`) are a list of fields with their lengths. `layout.parse(raw)` gives
  typed fields; `layout.with(record, changes)` returns a copy and leaves all other bytes alone.
- **Amounts** are `bigint` in hundredths. Never convert them to `number`. `fitDigits` drops the top
  digits where the old field was too short; `monthlyInterest` cuts and does not round.
- **Files** go through `JobFile`, which turns a failure into the message operators already know and
  exit code 999. A job contains no error handling of its own.
- **Exit codes:** 0 good, 4 some transactions rejected, 16 input refused, 998 or 999 a file failed.

## Things that look wrong and are not

Comments that start with "Kept from the old system" mark defects that were kept on purpose, so
that balances do not change without a decision. To fix one, change it, and expect the comparison
with the old program to fail in exactly the cases that show it.

## Making a change

1. `npm ci`, then `npm test` and `npm run typecheck` in this folder.
2. `py verify.py --quick` in the folder above compares with the original programs.
3. To add a field, change the layout. `tests/test_reader.py` compares layouts with the COBOL.
4. Keep functions under 60 lines and keep state inside a job; `maintainability.ts` checks both.
