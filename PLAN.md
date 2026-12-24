# Plan

## What is built

```
vendor/carddemo   original COBOL, untouched, at a pinned commit
legacy/           runner, platform stubs and file loader for the original
reader/           parses the COBOL: record layouts, file flow, control flow
modern/           the new TypeScript programs, no runtime dependencies
harness/          case generator, comparison, coverage, planted mistakes, chain
verify.py         runs every acceptance check
results/          numbers written by the harness, never by hand
```

The five programs form one nightly job:

```
daily transactions -> CBTRN02C post -> CBACT04C interest -> merge and sort
                   -> CBSTM03A statements, CBTRN03C report, CBACT01C account extract
```

One **case** is one complete run of one program on its own set of files. The same bytes go
to both sides. Return code, printed output and every output file must match exactly.

## Risks

| Risk | Answer |
|---|---|
| Docker, WSL and Java are not on this machine | Pinned GnuCOBOL 3.2 unpacked inside this folder; see DECISIONS.md 1 |
| Case isolation: state left over in a reused process | Re-run a sample with one process per case and compare |
| Measuring coverage changes the program | Probed build must give the same output as the clean build |
| Matching GnuCOBOL quirks that a mainframe does not have | Keep those inputs apart and list them as allowed differences |
| The new code turns into COBOL in TypeScript | Layouts are data, jobs are short functions, checked by a script |

## Order of work

1. Build and run the originals; probe odd behaviour.
2. Reader, then probes placed from the reader's branch list.
3. Port, one job at a time, against the harness.
4. Coverage-guided cases, then the large sweep.
5. 30-day chain.
6. Planted mistakes against each rung of evidence.
7. Documents, clean run.
