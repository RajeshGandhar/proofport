# Prior art

Read on 2026-12-24. Figures below are what each author reports; none were re-run here.

**The main idea is already taken.** Porting CardDemo's batch programs and comparing the
result with GnuCOBOL, byte for byte, has been done several times in public.

| Work | What it does well | What it leaves open |
|---|---|---|
| [gtogbes/lazarus](https://github.com/gtogbes/lazarus) | Three small COBOL programs ported to TypeScript, fuzzed against GnuCOBOL 3.1.2, smallest failing input reported, 7 seeded mutants | Not CardDemo; no indexed files or multi-day state; no COBOL branch coverage |
| [AgenticOp-io/chrysalis](https://github.com/AgenticOp-io/chrysalis) | Record and replay for PHP to TypeScript | PHP, scored by body similarity rather than exact bytes |
| [Certifying Repeatable Entry-Replay Witnesses](https://arxiv.org/abs/2610.27272) (arXiv 2610.27272) | One 33,429-line program, 849 cases, 78.1% of branches, 450 seeded defects | Its gate caught 47.6% of seeded defects and, by its own abstract, could not detect rounding and precision defects |
| [Locksmith Loop](https://arxiv.org/abs/2607.28271) (arXiv 2607.28271) | Coverage-driven tests with mocks, 91.90% branch coverage on an internal program | External calls are mocked, so file behaviour is not compared |
| [SEDCoT](https://arxiv.org/abs/2607.04092), [IBM's COBOL-to-Java testing](https://arxiv.org/abs/2504.10548) | Symbolic execution to generate tests | Unit level, not connected jobs |
| [EquivLab](https://github.com/AFR0011/EquivLab) | CBTRN02C only: compares test budgets and shows batch *sequences* catch 16/16 mutants where single batches catch 14/16 | One program |
| [cobarith](https://github.com/yashgix/cobarith) | 142 arithmetic statements from CardDemo, 142,280 cases, exact storage rule | Single statements, not programs |
| [RECAST](https://github.com/flowx-ai/carddemo-equivalence-study) | Pre-registered study of agent-built migrations of four batch steps | Five fixed data sets |
| [pay-modernization-demo](https://github.com/npsierra/pay-modernization-demo) | CBTRN02C, CBACT04C, CBACT01C in Java; sample data, edge cases, 200 random batches | No coverage figure, no planted mistakes, no chained days |
| [carddemo-modernization-demo PR 1](https://github.com/tedfoley-cog/carddemo-modernization-demo/pull/1) | Five jobs, four generated scenarios, COBOL statement coverage 66.6–85.9% | No planted mistakes, single day |
| [COG-GTM PR 215](https://github.com/COG-GTM/mainframe-modernization-carddemo/pull/215), [gitgalaxy](https://github.com/squid-protocol/gitgalaxy/pull/4089), [Syntaxe](https://syntaxeltd.com/note/carddemo-proof/) | Byte parity on CardDemo programs | Mostly the shipped sample data |

## The gap this project moves to

Everyone shows that their outputs match. Nobody we found shows **how much a match is
worth**: if the port did contain a mistake, which kind of evidence would have caught it?
EquivLab asks this for one program and arXiv 2610.27272 for one gate.

ProofPort plants 30 realistic translation mistakes across a chain of five connected
CardDemo programs and runs every mistake against each rung of evidence separately:

1. the sample data that ships with CardDemo,
2. a small suite that covers every branch of the original COBOL we can reach,
3. a large generated sweep,
4. a 30-day chained run.

The result tells a reviewer which rungs they can skip and which they cannot.

What we do not claim as new: byte comparison with GnuCOBOL, the known CardDemo quirks
(last account never updated, last amount counted twice, reject 103 replacing 102, the
51 by 10 statement table), or the exact storage rule. Others published those first.
