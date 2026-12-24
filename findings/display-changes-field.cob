      * GnuCOBOL 3.2: DISPLAY of a signed field changes the field.
      * cobc -x -std=ibm -fsign=EBCDIC display-changes-field.cob
      * Prints 000000150145, then 000000150145+, then 00000015014E.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SHOWS.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  AMOUNT          PIC S9(10)V99.
       01  AMOUNT-BYTES    REDEFINES AMOUNT PIC X(12).
       PROCEDURE DIVISION.
           MOVE '000000150145' TO AMOUNT-BYTES.
           DISPLAY AMOUNT-BYTES.
           DISPLAY AMOUNT.
           DISPLAY AMOUNT-BYTES.
           GOBACK.
