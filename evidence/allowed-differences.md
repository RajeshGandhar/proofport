## Allowed differences

Five, and each is narrow. D-1, D-2 and D-5 are refusals: the new program stops where the old one
goes on with damaged data. They are tested apart from the generated cases, with their own checks.
D-3 and D-4 are the only ones the comparison itself lets through.

| | Difference | Why | How it is kept narrow |
|---|---|---|---|
| D-1 | A statement batch with more than 51 cards or 10 transactions on one card is refused with code 16 | CBSTM03A writes past its table: transactions vanish from the statements without a warning, or the program crashes | Batches at the limit must match; batches over it must be refused |
| D-2 | An amount that is not digits and a sign is refused with code 16 | GnuCOBOL calculates with the garbage; a mainframe would normally stop. Matching GnuCOBOL would prove the wrong thing | The refusal names the bytes; the harness checks they are in the input and are invalid |
| D-3 | An amount of zero never carries a minus sign | GnuCOBOL copies a negative zero from the input and prints it as `-` | Only the sign byte may differ, and only where all digits are zero |
| D-4 | CBACT01C's log shows an unsigned input amount as it was read | `DISPLAY` in GnuCOBOL adds a sign to the field it prints (`findings/gnucobol.md`), and the program prints the whole record afterwards | Only in that log, only the last byte of an amount, only the same digit with a plus sign |
| D-5 | A failing file operation whose status the old program never looks at stops the job | The old program goes on with whatever is in memory | One injected error for each such operation |

Indexed files are compared as records in key order, because the new programs do not write
Berkeley DB files.
