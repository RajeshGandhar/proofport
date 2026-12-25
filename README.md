# ProofPort

Nobody signs off a COBOL migration because the new code looks right. ProofPort moves five connected
batch programs from [AWS CardDemo](https://github.com/aws-samples/aws-mainframe-modernization-carddemo)
to TypeScript and measures how much each kind of "the outputs match" evidence is really worth.

<!-- headline -->
**CardDemo's own sample data misses 12 of 30 planted translation mistakes. This evidence pack misses 0.**
<!-- end -->

![Planted mistakes caught by each kind of evidence](docs/caught.svg)

Thirty typical translation mistakes were planted in the new code, one at a time: interest rounded
instead of cut, a limit off by one, an old defect quietly fixed. Each was then run against each kind of
evidence separately. The full table is in [EVIDENCE.md](EVIDENCE.md).

<!-- lessons -->
- **Every branch covered is not enough.** The 83 cases that reach every reachable branch still miss 3 mistakes, such as a limit that is off by one cent.
- **Generated cases were the strongest evidence:** 30 of 30. The best hidden mistake needed 356 cases.
- **Thirty chained nights caught only 17**, fewer than one day of sample data (18), because the accounts that would show the others had expired. But the nights found a real defect in the new code that single-program cases cannot show: a record added by one program was read in the wrong order by the next.
<!-- end -->

<!-- numbers -->
| What was checked | Result |
|---|---|
| Generated cases compared byte for byte | 250,000 (50,000 per program) |
| Unexplained differences | 0 |
| Branch outcomes of the COBOL reached | 401 of 413 (97.1%) |
| Chained nights with identical files | 30 of 30 |
| Planted mistakes caught | 30 of 30 |
| Longest function in the new code | 34 lines |
<!-- end -->

"Unexplained" matters: there are five [allowed differences](EVIDENCE.md#allowed-differences), each with
its own check.

## In plain words

**What it does.** ProofPort is a worked example of a migration. Five old COBOL programs that do the nightly work of a sample credit card system were rewritten in TypeScript, and the old and the new are run side by side on the same files. Mistakes are then planted in the new code to find out which tests would have noticed them.

**Who it is for**

- Teams moving old COBOL or batch systems to a modern language.
- Managers and auditors who must decide whether "the outputs match" is enough to sign off.
- Developers who want a worked example of testing a rewrite against the original.

**Why it is useful.** Matching outputs on sample data feels safe, but it can hide real mistakes. This project measures how much each kind of test catches, so a team can choose evidence that is worth the effort.

**How to use it**

1. **Run one night:** on Windows, `py tools/demo.py` downloads a COBOL compiler, compiles the old programs, runs both systems and compares every file.
2. **Break it on purpose:** add `--mistake 11` and see how the difference is reported.
3. **Read the evidence:** [EVIDENCE.md](EVIDENCE.md) shows which kind of test caught which mistake, and [modern/GUIDE.md](modern/GUIDE.md) is a one-page tour of the new code.

The method is under [How it works](#how-it-works).

## Quick start

Windows, with Python and Node on the path (tested with Python 3.13 and Node 26). No administrator
rights, no Docker. Nothing is installed outside this folder.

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
| `py verify.py` | Every acceptance check from a clean state. Takes half an hour to an hour, most of it the large sweep |
| `py verify.py --quick` | The same with a small sweep, in about a quarter of an hour |
| `py -m reader build/legacy/clean/CBACT04C.cbl` | Record layouts, files and control flow of a COBOL program |
| `node modern/src/cli.ts night FOLDER` | Runs the new nightly job on a folder of files |

On Linux or macOS, with Docker:

```
docker build -t proofport -f docker/Dockerfile .
docker run --rm --network none proofport
```

The image builds GnuCOBOL 3.2 from its source archive and runs the quick checks as an ordinary user. A reviewing
session built it and ran it on 2026-12-25, and the quick checks passed. Without Docker, a Linux system with
GnuCOBOL 3.2, gcc, Python 3.12 and Node 22.18 or newer runs `python3 verify.py` directly. Do not run it as root:
one check plants a file that nobody may read, and root can read anything.

<!-- second_machine -->
A reviewing session repeated the full run on Linux (cobc (GnuCOBOL) 3.2.0, Python 3.13, Node 22): 17 of 17 files that `verify.py` writes, this page included, came out identical byte for byte to the ones from Windows.
<!-- end -->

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
