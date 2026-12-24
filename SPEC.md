# ProofPort: move an old COBOL program to modern code and show it behaves the same

## Problem
Banks and insurers still run COBOL. AI can rewrite it, but nobody signs off on "looks right". Convert real batch programs and produce evidence that old and new agree, to the last paisa.

## Prior work to read first
- gtogbes/lazarus: three small programs ported to TypeScript and fuzzed against GnuCOBOL
- AgenticOp-io/chrysalis: the same idea for PHP
- Certifying Repeatable Entry-Replay Witnesses for COBOL-to-Java Migration (arXiv 2610.27272)
- AWS CardDemo, an open source credit card application in COBOL. Others have used it too, so compare with their results.

## Build
1. Choose at least four connected CardDemo batch programs that GnuCOBOL can compile, including indexed files and packed decimals. Record which programs were left out and why.
2. A reader that extracts data layouts, file flow and paragraph-level control flow from the source.
3. Modern versions in Java or TypeScript that a developer would accept in review: clear names, small functions, exact decimal types. Not line-by-line COBOL in new syntax.
4. An equivalence harness: run the original under GnuCOBOL in Docker and the new version on the same files. Compare every output file, return code and report byte by byte, with a short list of allowed differences.
5. Input generation guided by branch coverage of the original COBOL, including bad data, overflow, sign nibbles, empty files and end-of-month dates.
6. The four programs run as one nightly job over 30 simulated days, so errors would build up and show.
7. An evidence pack: coverage, inputs tried, differences found and fixed, and a list of what is still not shown.

## Hard parts
Decimal truncation rules, packed and zoned numbers, redefined fields, indexed file behaviour. GnuCOBOL is not a mainframe; say what that means for the claim.

## Acceptance checks
1. Four or more programs compile and run under pinned GnuCOBOL.
2. Generated inputs reach at least 90% branch coverage of the original programs, or list each unreached branch.
3. Zero unexplained differences over 50,000 generated cases per program.
4. The 30-day chained run ends with identical files.
5. Thirty planted translation mistakes: at least 95% are caught.
6. A maintainability check: no function over 60 lines, no global mutable state, and a one-page guide to the new code.
