# Report

Written 25 December 2026. Measured numbers come from the last full run of `verify.py`; see
`results/` and [EVIDENCE.md](EVIDENCE.md).

## What was built

- **Five CardDemo batch programs in TypeScript** (`modern/`), run as one nightly job, with a one-page guide.
- **The originals under GnuCOBOL 3.2.0**, pinned by SHA-256, with a runner that starts each case clean.
- **A COBOL reader** for record layouts, files, paragraphs and branches. It writes `docs/programs/`
  and places the coverage probes. A test compares the new record layouts with the ones it reads.
- **A harness** that generates files, runs both sides, compares every byte, injects file errors, runs
  thirty chained nights and plants thirty mistakes.
- **An evidence pack** written from the results, and a list of defects in the originals (`findings/`).

## What was measured

| Check in SPEC.md | Result |
|---|---|
| 1. Four or more programs under pinned GnuCOBOL | 5 programs |
| 2. 90% of branches, or a list of the rest | 401 of 413 (97.1%); lowest program 90.9%; all 12 others listed with a reason |
| 3. No unexplained difference in 50,000 cases per program | 0 in 250,000 |
| 4. Thirty chained nights end with identical files | 0 differences on any night |
| 5. Thirty planted mistakes, 95% caught | 30 of 30 |
| 6. Short functions, no global state, one-page guide | Longest 34 lines; none; 41 lines |

The more useful result is which evidence caught what. CardDemo's sample data caught 18 of 30, the
branch coverage suite 27, generated cases 30, and thirty chained nights 17.

## What surprised us

- **Thirty nights caught fewer mistakes than one day of sample data.** The last shipped account expired in
  2023, so nothing is posted to it in 2024 and the defects around the last account stay hidden. The
  input was left as it was; changing it after seeing the result would have made the number meaningless.
- **All 30 were caught, which says as much about the mistakes as about the tests.** The
  hardest one needed 356 generated cases, far below the 50,000 asked for. A stronger test would use
  mistakes planted by someone else.
- **The test harness had more bugs than expected**, among them data left over from the previous case.
  They are listed in EVIDENCE.md next to the bugs in the new code.
- **Our first explanation of one difference was wrong.** We blamed `MOVE` for changing an input field; a
  small program showed that `DISPLAY` does it. See `findings/gnucobol.md`.

## What was not done, or only partly

- **Docker came late.** The brief asks for GnuCOBOL in Docker. The machine this was built on has no Docker, so
  GnuCOBOL ran natively from pinned packages and the first `docker/Dockerfile` was written blind. A reviewing
  session on Linux found that the original code could not pass there at all: Linux keeps only the low eight bits
  of an exit status, so abend codes 999 and 998 arrived as 231 and 230 and were scored as crashes, and the test
  that puts a folder in place of an input file does nothing on Linux, where a folder can be opened for reading.
  Both are fixed. The same session rewrote the Dockerfile, built the image and ran it with the network off: the
  quick checks pass. The full run was repeated on Linux outside Docker; see the README.
- **CI was never run while this was being built**, because nothing was pushed. It first ran on GitHub on
  25 December 2026 and both jobs passed: the quick checks on Windows, and the Linux job, which builds the same
  image and runs it with the network off. How its runs end now is on the repository's Actions page.
- **"Bad data" is only partly inside the 50,000.** Overflow, all sign bytes, missing signs and empty files are.
  Bytes that are not digits are tested apart, because there the new programs refuse on purpose.
- **Allowed differences are used often in one program.** About a third of the CBACT01C cases need D-3
  (the sign of a zero), because its input is full of zeros with a minus sign.
- **One unexplained test failure.** In one of two quick runs after the full run, the Python tests in `tests/`
  (reader, comparison, code measurements) failed once. The check did not keep their output, so the
  cause is unknown. They then passed 320 times in a row under load and in the next quick run. The check
  now prints the output if it happens again. The comparison results of that run were not affected.
- **Interest runs every night**, not monthly as in CardDemo's scheduler files.
- **No model evaluation.** SPEC.md has none; no API key was set, nothing was spent.
- Prior art was searched on 24 December 2026. The main idea had been done before; PRIOR-ART.md says so and
  says what this project adds.
- Everything not covered by the evidence is listed at the end of EVIDENCE.md, first of all that GnuCOBOL
  is not a mainframe.

## For the owner to decide

1. Whether to send the reports in `findings/`. Nothing was sent.
2. The commits carry a placeholder author, "ProofPort maintainer".
3. Which kept defects to fix. Each has a comment in the code and a line in `findings/carddemo.md`.
