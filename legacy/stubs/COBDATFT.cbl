      *> Stands in for the assembler routine app/asm/COBDATFT.asm, written
      *> from its source. Reformats a date; on a bad request it only sets
      *> the error message.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. COBDATFT.
       DATA DIVISION.
       LINKAGE SECTION.
       01  LK-REC.
           05  LK-IN-TYPE     PIC X.
           05  LK-IN-DATE     PIC X(20).
           05  LK-OUT-TYPE    PIC X.
           05  LK-OUT-DATE    PIC X(20).
           05  LK-ERROR       PIC X(38).
       PROCEDURE DIVISION USING LK-REC.
           EVALUATE TRUE
             WHEN LK-IN-TYPE = '1' AND LK-IN-DATE(5:1) NOT = '-'
                  AND LK-OUT-TYPE NOT = '2'
               MOVE LK-IN-DATE(1:4) TO LK-OUT-DATE(1:4)
               MOVE '-'             TO LK-OUT-DATE(5:1)
               MOVE LK-IN-DATE(5:2) TO LK-OUT-DATE(6:2)
               MOVE '-'             TO LK-OUT-DATE(8:1)
               MOVE LK-IN-DATE(7:2) TO LK-OUT-DATE(9:2)
             WHEN LK-IN-TYPE = '2' AND LK-OUT-TYPE NOT = '1'
               MOVE LK-IN-DATE(1:4) TO LK-OUT-DATE(1:4)
               MOVE LK-IN-DATE(6:2) TO LK-OUT-DATE(5:2)
               MOVE LK-IN-DATE(9:2) TO LK-OUT-DATE(7:2)
             WHEN OTHER
               MOVE 'INVALID INPUT' TO LK-ERROR(1:13)
           END-EVALUATE
           GOBACK.
