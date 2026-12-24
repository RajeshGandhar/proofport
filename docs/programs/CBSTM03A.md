# CBSTM03A

Written by `python -m reader`; do not edit.

## Files

| DD name | Organisation | Key | Length | Operations |
|---|---|---|--:|---|
| STMTFILE | sequential |  | 80 | open, close, write |
| HTMLFILE | sequential |  | 100 | open, close, write |

## Paragraphs

| Paragraph | Statements | Branch outcomes |
|---|--:|--:|
| (entry) | 2 | 0 |
| 0000-START | 11 | 6 |
| 1000-MAINLINE | 15 | 6 |
| 9999-GOBACK | 1 | 0 |
| 1000-XREFFILE-GET-NEXT | 13 | 3 |
| 2000-CUSTFILE-GET | 15 | 2 |
| 3000-ACCTFILE-GET | 15 | 2 |
| 4000-TRNXFILE-GET | 30 | 6 |
| 5000-CREATE-STATEMENT | 27 | 0 |
| 5100-WRITE-HTML-HEADER | 44 | 0 |
| 5100-EXIT | 1 | 0 |
| 5200-WRITE-HTML-NMADBS | 76 | 0 |
| 5200-EXIT | 1 | 0 |
| 6000-WRITE-TRANS | 30 | 0 |
| 8100-FILE-OPEN | 1 | 0 |
| 8100-TRNXFILE-OPEN | 24 | 4 |
| 8200-XREFFILE-OPEN | 12 | 2 |
| 8300-CUSTFILE-OPEN | 12 | 2 |
| 8400-ACCTFILE-OPEN | 11 | 2 |
| 8500-READTRNX-READ | 20 | 5 |
| 8599-EXIT | 4 | 0 |
| 9100-TRNXFILE-CLOSE | 10 | 2 |
| 9200-XREFFILE-CLOSE | 10 | 2 |
| 9300-CUSTFILE-CLOSE | 10 | 2 |
| 9400-ACCTFILE-CLOSE | 10 | 2 |
| 9999-ABEND-PROGRAM | 2 | 0 |

## Control flow

Error reporting paragraphs are left out.

```mermaid
flowchart LR
  p0["0000-START"] -->|alters 8100-FILE-OPEN to| p1["8100-TRNXFILE-OPEN"]
  p0["0000-START"] -->|alters 8100-FILE-OPEN to| p2["8200-XREFFILE-OPEN"]
  p0["0000-START"] -->|alters 8100-FILE-OPEN to| p3["8300-CUSTFILE-OPEN"]
  p0["0000-START"] -->|alters 8100-FILE-OPEN to| p4["8400-ACCTFILE-OPEN"]
  p0["0000-START"] -->|go to| p5["8100-FILE-OPEN"]
  p0["0000-START"] -->|go to| p6["8500-READTRNX-READ"]
  p0["0000-START"] -->|go to| p7["9999-GOBACK"]
  p8["1000-MAINLINE"] --> p9["1000-XREFFILE-GET-NEXT"]
  p8["1000-MAINLINE"] --> p10["2000-CUSTFILE-GET"]
  p8["1000-MAINLINE"] --> p11["3000-ACCTFILE-GET"]
  p8["1000-MAINLINE"] --> p12["4000-TRNXFILE-GET"]
  p8["1000-MAINLINE"] --> p13["5000-CREATE-STATEMENT"]
  p8["1000-MAINLINE"] --> p14["9100-TRNXFILE-CLOSE"]
  p8["1000-MAINLINE"] --> p15["9200-XREFFILE-CLOSE"]
  p8["1000-MAINLINE"] --> p16["9300-CUSTFILE-CLOSE"]
  p8["1000-MAINLINE"] --> p17["9400-ACCTFILE-CLOSE"]
  p9["1000-XREFFILE-GET-NEXT"] -->|call| p18["CBSTM03B"]
  p10["2000-CUSTFILE-GET"] -->|call| p18["CBSTM03B"]
  p11["3000-ACCTFILE-GET"] -->|call| p18["CBSTM03B"]
  p12["4000-TRNXFILE-GET"] --> p19["6000-WRITE-TRANS"]
  p13["5000-CREATE-STATEMENT"] --> p20["5100-WRITE-HTML-HEADER"]
  p13["5000-CREATE-STATEMENT"] --> p21["5200-WRITE-HTML-NMADBS"]
  p5["8100-FILE-OPEN"] -->|go to| p1["8100-TRNXFILE-OPEN"]
  p1["8100-TRNXFILE-OPEN"] -->|call| p18["CBSTM03B"]
  p1["8100-TRNXFILE-OPEN"] -->|go to| p0["0000-START"]
  p2["8200-XREFFILE-OPEN"] -->|call| p18["CBSTM03B"]
  p2["8200-XREFFILE-OPEN"] -->|go to| p0["0000-START"]
  p3["8300-CUSTFILE-OPEN"] -->|call| p18["CBSTM03B"]
  p3["8300-CUSTFILE-OPEN"] -->|go to| p0["0000-START"]
  p4["8400-ACCTFILE-OPEN"] -->|call| p18["CBSTM03B"]
  p4["8400-ACCTFILE-OPEN"] -->|go to| p8["1000-MAINLINE"]
  p6["8500-READTRNX-READ"] -->|call| p18["CBSTM03B"]
  p6["8500-READTRNX-READ"] -->|go to| p6["8500-READTRNX-READ"]
  p6["8500-READTRNX-READ"] -->|go to| p22["8599-EXIT"]
  p22["8599-EXIT"] -->|go to| p0["0000-START"]
  p14["9100-TRNXFILE-CLOSE"] -->|call| p18["CBSTM03B"]
  p15["9200-XREFFILE-CLOSE"] -->|call| p18["CBSTM03B"]
  p16["9300-CUSTFILE-CLOSE"] -->|call| p18["CBSTM03B"]
  p17["9400-ACCTFILE-CLOSE"] -->|call| p18["CBSTM03B"]
```

## Records

### TRNX-RECORD (350 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 32 | TRNX-KEY | group |  |
| 0 | 16 | TRNX-CARD-NUM | text 16 |  |
| 16 | 16 | TRNX-ID | text 16 |  |
| 32 | 318 | TRNX-REST | group |  |
| 32 | 2 | TRNX-TYPE-CD | text 2 |  |
| 34 | 4 | TRNX-CAT-CD | digits 4 |  |
| 38 | 10 | TRNX-SOURCE | text 10 |  |
| 48 | 100 | TRNX-DESC | text 100 |  |
| 148 | 11 | TRNX-AMT | zoned 9.2 |  |
| 159 | 9 | TRNX-MERCHANT-ID | digits 9 |  |
| 168 | 50 | TRNX-MERCHANT-NAME | text 50 |  |
| 218 | 50 | TRNX-MERCHANT-CITY | text 50 |  |
| 268 | 10 | TRNX-MERCHANT-ZIP | text 10 |  |
| 278 | 26 | TRNX-ORIG-TS | text 26 |  |
| 304 | 26 | TRNX-PROC-TS | text 26 |  |
| 330 | 20 | FILLER | text 20 |  |

### CARD-XREF-RECORD (50 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 16 | XREF-CARD-NUM | text 16 |  |
| 16 | 9 | XREF-CUST-ID | digits 9 |  |
| 25 | 11 | XREF-ACCT-ID | digits 11 |  |
| 36 | 14 | FILLER | text 14 |  |

### CUSTOMER-RECORD (500 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 9 | CUST-ID | digits 9 |  |
| 9 | 25 | CUST-FIRST-NAME | text 25 |  |
| 34 | 25 | CUST-MIDDLE-NAME | text 25 |  |
| 59 | 25 | CUST-LAST-NAME | text 25 |  |
| 84 | 50 | CUST-ADDR-LINE-1 | text 50 |  |
| 134 | 50 | CUST-ADDR-LINE-2 | text 50 |  |
| 184 | 50 | CUST-ADDR-LINE-3 | text 50 |  |
| 234 | 2 | CUST-ADDR-STATE-CD | text 2 |  |
| 236 | 3 | CUST-ADDR-COUNTRY-CD | text 3 |  |
| 239 | 10 | CUST-ADDR-ZIP | text 10 |  |
| 249 | 15 | CUST-PHONE-NUM-1 | text 15 |  |
| 264 | 15 | CUST-PHONE-NUM-2 | text 15 |  |
| 279 | 9 | CUST-SSN | digits 9 |  |
| 288 | 20 | CUST-GOVT-ISSUED-ID | text 20 |  |
| 308 | 10 | CUST-DOB-YYYYMMDD | text 10 |  |
| 318 | 10 | CUST-EFT-ACCOUNT-ID | text 10 |  |
| 328 | 1 | CUST-PRI-CARD-HOLDER-IND | text 1 |  |
| 329 | 3 | CUST-FICO-CREDIT-SCORE | digits 3 |  |
| 332 | 168 | FILLER | text 168 |  |

### ACCOUNT-RECORD (300 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 11 | ACCT-ID | digits 11 |  |
| 11 | 1 | ACCT-ACTIVE-STATUS | text 1 |  |
| 12 | 12 | ACCT-CURR-BAL | zoned 10.2 |  |
| 24 | 12 | ACCT-CREDIT-LIMIT | zoned 10.2 |  |
| 36 | 12 | ACCT-CASH-CREDIT-LIMIT | zoned 10.2 |  |
| 48 | 10 | ACCT-OPEN-DATE | text 10 |  |
| 58 | 10 | ACCT-EXPIRAION-DATE | text 10 |  |
| 68 | 10 | ACCT-REISSUE-DATE | text 10 |  |
| 78 | 12 | ACCT-CURR-CYC-CREDIT | zoned 10.2 |  |
| 90 | 12 | ACCT-CURR-CYC-DEBIT | zoned 10.2 |  |
| 102 | 10 | ACCT-ADDR-ZIP | text 10 |  |
| 112 | 10 | ACCT-GROUP-ID | text 10 |  |
| 122 | 178 | FILLER | text 178 |  |

### COMP-VARIABLES (8 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 2 | CR-CNT | comp 4 |  |
| 2 | 2 | TR-CNT | comp 4 |  |
| 4 | 2 | CR-JMP | comp 4 |  |
| 6 | 2 | TR-JMP | comp 4 |  |

### COMP3-VARIABLES (6 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 6 | WS-TOTAL-AMT | comp-3 9.2 |  |

### MISC-VARIABLES (36 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 8 | WS-FL-DD | text 8 |  |
| 8 | 11 | WS-TRN-AMT | zoned 9.2 |  |
| 19 | 16 | WS-SAVE-CARD | text 16 |  |
| 35 | 1 | END-OF-FILE | text 1 |  |

### WS-M03B-AREA (1040 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 8 | WS-M03B-DD | text 8 |  |
| 8 | 1 | WS-M03B-OPER | text 1 |  |
| 9 | 2 | WS-M03B-RC | text 2 |  |
| 11 | 25 | WS-M03B-KEY | text 25 |  |
| 36 | 4 | WS-M03B-KEY-LN | zoned 4 |  |
| 40 | 1000 | WS-M03B-FLDT | text 1000 |  |

### STATEMENT-LINES (1360 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 80 | ST-LINE0 | group |  |
| 0 | 31 | FILLER | text 31 |  |
| 31 | 18 | FILLER | text 18 |  |
| 49 | 31 | FILLER | text 31 |  |
| 80 | 80 | ST-LINE1 | group |  |
| 80 | 75 | ST-NAME | text 75 |  |
| 155 | 5 | FILLER | text 5 |  |
| 160 | 80 | ST-LINE2 | group |  |
| 160 | 50 | ST-ADD1 | text 50 |  |
| 210 | 30 | FILLER | text 30 |  |
| 240 | 80 | ST-LINE3 | group |  |
| 240 | 50 | ST-ADD2 | text 50 |  |
| 290 | 30 | FILLER | text 30 |  |
| 320 | 80 | ST-LINE4 | group |  |
| 320 | 80 | ST-ADD3 | text 80 |  |
| 400 | 80 | ST-LINE5 | group |  |
| 400 | 80 | FILLER | text 80 |  |
| 480 | 80 | ST-LINE6 | group |  |
| 480 | 33 | FILLER | text 33 |  |
| 513 | 14 | FILLER | text 14 |  |
| 527 | 33 | FILLER | text 33 |  |
| 560 | 80 | ST-LINE7 | group |  |
| 560 | 20 | FILLER | text 20 |  |
| 580 | 20 | ST-ACCT-ID | text 20 |  |
| 600 | 40 | FILLER | text 40 |  |
| 640 | 80 | ST-LINE8 | group |  |
| 640 | 20 | FILLER | text 20 |  |
| 660 | 13 | ST-CURR-BAL | text 13 |  |
| 673 | 7 | FILLER | text 7 |  |
| 680 | 40 | FILLER | text 40 |  |
| 720 | 80 | ST-LINE9 | group |  |
| 720 | 20 | FILLER | text 20 |  |
| 740 | 20 | ST-FICO-SCORE | text 20 |  |
| 760 | 40 | FILLER | text 40 |  |
| 800 | 80 | ST-LINE10 | group |  |
| 800 | 80 | FILLER | text 80 |  |
| 880 | 80 | ST-LINE11 | group |  |
| 880 | 30 | FILLER | text 30 |  |
| 910 | 20 | FILLER | text 20 |  |
| 930 | 30 | FILLER | text 30 |  |
| 960 | 80 | ST-LINE12 | group |  |
| 960 | 80 | FILLER | text 80 |  |
| 1040 | 80 | ST-LINE13 | group |  |
| 1040 | 16 | FILLER | text 16 |  |
| 1056 | 51 | FILLER | text 51 |  |
| 1107 | 13 | FILLER | text 13 |  |
| 1120 | 80 | ST-LINE14 | group |  |
| 1120 | 16 | ST-TRANID | text 16 |  |
| 1136 | 1 | FILLER | text 1 |  |
| 1137 | 49 | ST-TRANDT | text 49 |  |
| 1186 | 1 | FILLER | text 1 |  |
| 1187 | 13 | ST-TRANAMT | text 13 |  |
| 1200 | 80 | ST-LINE14A | group |  |
| 1200 | 10 | FILLER | text 10 |  |
| 1210 | 56 | FILLER | text 56 |  |
| 1266 | 1 | FILLER | text 1 |  |
| 1267 | 13 | ST-TOTAL-TRAMT | text 13 |  |
| 1280 | 80 | ST-LINE15 | group |  |
| 1280 | 32 | FILLER | text 32 |  |
| 1312 | 16 | FILLER | text 16 |  |
| 1328 | 32 | FILLER | text 32 |  |

### HTML-LINES (535 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 100 | HTML-FIXED-LN | text 100 |  |
| 100 | 59 | HTML-L11 | group |  |
| 100 | 34 | FILLER | text 34 |  |
| 134 | 20 | L11-ACCT | text 20 |  |
| 154 | 5 | FILLER | text 5 |  |
| 159 | 76 | HTML-L23 | group |  |
| 159 | 26 | FILLER | text 26 |  |
| 185 | 50 | L23-NAME | text 50 |  |
| 235 | 100 | HTML-ADDR-LN | text 100 |  |
| 335 | 100 | HTML-BSIC-LN | text 100 |  |
| 435 | 100 | HTML-TRAN-LN | text 100 |  |

### WS-TRNX-TABLE (171156 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 3356 | WS-CARD-TBL | group | repeats 51 times |
| 0 | 16 | WS-CARD-NUM | text 16 |  |
| 16 | 334 | WS-TRAN-TBL | group | repeats 10 times |
| 16 | 16 | WS-TRAN-NUM | text 16 |  |
| 32 | 318 | WS-TRAN-REST | text 318 |  |

### WS-TRN-TBL-CNTR (102 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 2 | WS-TRN-TBL-CTR | group | repeats 51 times |
| 0 | 2 | WS-TRCT | comp 4 |  |

### PSA-BLOCK (544 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 536 | FILLER | text 536 |  |
| 536 | 8 | TCB-POINT | group |  |

### TCB-BLOCK (20 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 12 | FILLER | text 12 |  |
| 12 | 8 | TIOT-POINT | group |  |

### TIOT-BLOCK (24 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 8 | TIOTNJOB | text 8 |  |
| 8 | 8 | TIOTJSTP | text 8 |  |
| 16 | 8 | TIOTPSTP | text 8 |  |

### TIOT-ENTRY (24 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 20 | TIOT-SEG | group |  |
| 0 | 1 | TIO-LEN | text 1 |  |
| 1 | 3 | FILLER | text 3 |  |
| 4 | 8 | TIOCDDNM | text 8 |  |
| 12 | 5 | FILLER | text 5 |  |
| 17 | 3 | UCB-ADDR | text 3 |  |
| 20 | 4 | FILLER | text 4 |  |
