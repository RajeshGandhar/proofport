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
