# ProofPort

Nobody signs off a COBOL migration because the new code looks right. ProofPort moves five connected
batch programs from [AWS CardDemo](https://github.com/aws-samples/aws-mainframe-modernization-carddemo)
to TypeScript and measures how much each kind of "the outputs match" evidence is really worth.

<!-- headline -->
<!-- end -->

![Planted mistakes caught by each kind of evidence](docs/caught.svg)

Thirty typical translation mistakes were planted in the new code, one at a time: interest rounded
instead of cut, a limit off by one, an old defect quietly fixed. Each was then run against each kind of
evidence separately. The full table is in [EVIDENCE.md](EVIDENCE.md).

<!-- numbers -->
<!-- end -->

"Unexplained" matters: there are five [allowed differences](EVIDENCE.md#allowed-differences), each with
its own check.

## Quick start

Windows, with Python 3.11 or later and Node 22.18 or later. No administrator rights, no Docker.
Nothing is installed outside this folder.

```
py tools/demo.py
```

This downloads a pinned GnuCOBOL (about 110 MB), compiles the original programs, runs one night on both
systems and compares every file. Then break the new code on purpose and see what is reported:

```
py tools/demo.py --mistake 11
```

Everything else:

| Command | What it does |
|---|---|
| `py verify.py` | Every acceptance check from a clean state. The large sweep takes most of an hour or more |
| `py verify.py --quick` | The same with a small sweep, in a few minutes |
| `py -m reader build/legacy/clean/CBACT04C.cbl` | Record layouts, files and control flow of a COBOL program |
| `node modern/src/cli.ts night FOLDER` | Runs the new nightly job on a folder of files |

On Linux, `docker/Dockerfile` should do the same job, but it has **not been built or run**.

## How it works

```
                 +--> original COBOL, GnuCOBOL 3.2 --+
generated files -+                                   +--> compare return code, log, every file
                 +--> new TypeScript ----------------+
```

- `reader/` parses the COBOL and finds every branch. Probes on those branches guide the inputs.
- `harness/` makes the inputs, runs both sides, compares bytes, injects file errors, plants mistakes.
- `modern/` is the new code. Start with its one-page [guide](modern/GUIDE.md).
- `docs/programs/` describes each COBOL program, written by the reader.

The five programs are one nightly job: post transactions, charge interest, print statements, print the
report, extract accounts. The sixth module, CBSTM03B, is a helper of the statement program.

## Limits

- **GnuCOBOL is not a mainframe.** The claim is "same as GnuCOBOL 3.2", not "same as z/OS".
  Sort order, invalid digits and compiler options can differ there.
- The new code repeats the old defects on purpose. They are listed in
  [findings/carddemo.md](findings/carddemo.md) for someone to decide about.
- The mistakes were planted by the author of the tests, before any was run. Someone else would plant others.
- Small files only; speed and memory with millions of records were not measured.
- The complete list is in [EVIDENCE.md](EVIDENCE.md#what-is-still-not-shown).

## Related work

Comparing a CardDemo port with GnuCOBOL byte by byte is not new.
[lazarus](https://github.com/gtogbes/lazarus) fuzzed three small programs ported to TypeScript.
[EquivLab](https://github.com/AFR0011/EquivLab) compared test budgets for one CardDemo program and
showed that sequences of batches catch mistakes that single batches miss.
[Certifying Repeatable Entry-Replay Witnesses](https://arxiv.org/abs/2610.27272) seeded defects into one
large program. [chrysalis](https://github.com/AgenticOp-io/chrysalis) does record and replay for PHP.
What this project adds is the comparison of several kinds of evidence over a chain of programs.
[PRIOR-ART.md](PRIOR-ART.md) has the details and more projects.

## How this was built and checked

Built with [Claude Code](https://claude.com/claude-code), working alone from [SPEC.md](SPEC.md). Every
measured number above comes from `results/`, which `verify.py` writes; no person has reviewed the code
yet. What was left out or went wrong is in [REPORT.md](REPORT.md).

License: MIT. The files in `vendor/carddemo/` are AWS's, under Apache 2.0.
