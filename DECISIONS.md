# Decisions

1. **GnuCOBOL runs natively here, not in Docker.** The brief asks for Docker. This machine
   has no Docker, no WSL and no administrator rights to add them. The same compiler
   version (3.2.0) comes from the MSYS2 package archive, pinned by SHA-256 in
   `toolchain.lock.json` and unpacked into `.toolchain/`. `docker/Dockerfile` is provided
   for Linux but was **not run**; treat it as untested.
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
