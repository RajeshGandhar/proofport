# Decisions

1. **GnuCOBOL runs natively here, not in Docker.** The brief asks for Docker. This machine
   has no Docker, no WSL and no administrator rights to add them. The same compiler
   version (3.2.0) comes from the MSYS2 package archive, pinned by SHA-256 in
   `toolchain.lock.json` and unpacked into `.toolchain/`. `docker/Dockerfile` was first
   written without being run. A later review on Linux rewrote it, built it and ran it; it
   builds GnuCOBOL 3.2 from the source archive, pinned by SHA-256, because Linux
   distributions package different versions.
2. **TypeScript, not Java.** Node is installed and runs TypeScript directly; Java is not.
   The new code has no runtime dependencies.
3. **Five programs, not four.** CBTRN02C, CBACT04C, CBSTM03A (with its helper CBSTM03B),
   CBTRN03C, and CBACT01C. The fifth is there because it writes packed decimals,
   a repeating group and variable-length records to files; the others only use packed
   decimals internally.
4. **Left out:** CBACT02C, CBACT03C, CBCUS01C (print one file, no logic), CBTRN01C (reads
   and prints, posts nothing), CBEXPORT and CBIMPORT (not part of the nightly chain), and
   the online CICS programs (GnuCOBOL has no CICS).
5. **Two source changes to the originals**, made at build time so `vendor/` stays
   untouched: tabs in `CUSTREC.cpy` become spaces, and CBSTM03A loses its walk through
   z/OS control blocks. Two platform routines are replaced: `CEE3ABD` (abend) and the
   assembler `COBDATFT` (date format).
6. **`-std=ibm -fsign=EBCDIC`.** CardDemo's sample data stores signs as mainframe
   overpunch characters (`{`, `A`–`I`, `}`, `J`–`R`).
7. **Known defects are kept.** A migration that quietly changes balances cannot be signed
   off. Each kept defect is named in the code and listed for the business to decide.
8. **Invalid digits stop the new program.** GnuCOBOL calculates with garbage: `A` counts
   as 1 and `.` as 14. A mainframe would normally stop with a data exception. Copying
   GnuCOBOL here would prove agreement with the emulator, not the bank's system. These
   inputs are tested apart from the 50,000 and the harness checks that the byte the new
   program complains about really is invalid.
9. **Indexed files are compared by content**, as fixed-length records in key order. The new
   programs do not read Berkeley DB files, so physical file bytes are not comparable.
10. **The clock is frozen** per batch of cases, so timestamps are compared too rather than
    masked.
11. **Disk flushing is switched off** in the scratch runner. It changes durability after a
    power cut, not file content, and it dominated the run time.
12. **Refusals and allowed differences are few and numbered** D-1 to D-5 in `EVIDENCE.md`. The
    comparison itself only lets two of them through, both about the sign byte of an amount.
13. **Rare failures are rare in the large sweep.** A case that ends the COBOL process costs a
    process start. Missing files and records appear in well under one case in a hundred there, and
    ten times as often in the coverage suite, which also injects file errors.
14. **Each night-run side has its own sort step.** The COBOL side sorts in Python, the new side in
    `modern/src/nightly.ts`. One shared sort would hide a wrong one.
15. **Interest runs every night in the 30-day run.** The brief asks for one nightly job. CardDemo's
    scheduler files run interest monthly.
16. **CI runs `verify.py --quick`.** It compares 5,000 cases per program and says plainly that check
    3 was not run in full. Only the full run can pass check 3.
17. **Mistakes are planted by text replacement in a copy of the source**, and planting fails if the
    text is not found exactly once. A mistake that silently changes nothing would count as missed.
18. **INTERVIEW.md is not kept in this repository.** CLAUDE.md asks for it. It holds the owner's own
    notes for explaining the project, and nothing the project needs, so it stays with the owner.
