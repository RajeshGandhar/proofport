# Behaviour of GnuCOBOL 3.2 worth reporting

**Not reported to anyone.** Sending this on is left to the owner. Not checked against the current
development version.

- `DISPLAY` of a signed zoned field whose last byte is a plain digit changes the field: with
  `-std=ibm -fsign=EBCDIC` the byte `5` becomes `E`. `MOVE`, `IF` and `COMPUTE` on the same field
  leave it alone. Printing a field should not change it. Reproduced by
  `findings/display-changes-field.cob`. In CBACT01C it changes the record that is printed and
  written afterwards.
- File record areas keep their content after `CANCEL` and a new `CALL`, unless
  `COB_PHYSICAL_CANCEL` is set. This matters to anyone who runs many tests in one process.
