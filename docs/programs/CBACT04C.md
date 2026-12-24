# CBACT04C

Written by `python -m reader`; do not edit.

## Files

| DD name | Organisation | Key | Length | Operations |
|---|---|---|--:|---|
| TCATBALF | indexed | FD-TRAN-CAT-KEY | 50 | open, read, close |
| XREFFILE | indexed | FD-XREF-CARD-NUM, alternate FD-XREF-ACCT-ID | 50 | open, read, close |
| ACCTFILE | indexed | FD-ACCT-ID | 300 | open, rewrite, read, close |
| DISCGRP | indexed | FD-DISCGRP-KEY | 50 | open, read, close |
| TRANSACT | sequential |  | 350 | open, write, close |

## Paragraphs

| Paragraph | Statements | Branch outcomes |
|---|--:|--:|
| (entry) | 37 | 12 |
| 0000-TCATBALF-OPEN | 12 | 4 |
| 0100-XREFFILE-OPEN | 12 | 4 |
| 0200-DISCGRP-OPEN | 12 | 4 |
| 0300-ACCTFILE-OPEN | 12 | 4 |
| 0400-TRANFILE-OPEN | 12 | 4 |
| 1000-TCATBALF-GET-NEXT | 15 | 8 |
| 1050-UPDATE-ACCOUNT | 14 | 4 |
| 1100-GET-ACCT-DATA | 12 | 6 |
| 1110-GET-XREF-DATA | 12 | 6 |
| 1200-GET-INTEREST-RATE | 16 | 8 |
| 1200-A-GET-DEFAULT-INT-RATE | 11 | 4 |
| 1300-COMPUTE-INTEREST | 4 | 0 |
| 1300-B-WRITE-TX | 26 | 4 |
| 1400-COMPUTE-FEES | 1 | 0 |
| 9000-TCATBALF-CLOSE | 12 | 4 |
| 9100-XREFFILE-CLOSE | 12 | 4 |
| 9200-DISCGRP-CLOSE | 12 | 4 |
| 9300-ACCTFILE-CLOSE | 12 | 4 |
| 9400-TRANFILE-CLOSE | 12 | 4 |
| Z-GET-DB2-FORMAT-TIMESTAMP | 12 | 0 |
| 9999-ABEND-PROGRAM | 4 | 0 |
| 9910-DISPLAY-IO-STATUS | 10 | 2 |

## Control flow

Error reporting paragraphs are left out.

```mermaid
flowchart LR
  p0["(entry)"] --> p1["0000-TCATBALF-OPEN"]
  p0["(entry)"] --> p2["0100-XREFFILE-OPEN"]
  p0["(entry)"] --> p3["0200-DISCGRP-OPEN"]
  p0["(entry)"] --> p4["0300-ACCTFILE-OPEN"]
  p0["(entry)"] --> p5["0400-TRANFILE-OPEN"]
  p0["(entry)"] --> p6["1000-TCATBALF-GET-NEXT"]
  p0["(entry)"] --> p7["1050-UPDATE-ACCOUNT"]
  p0["(entry)"] --> p8["1100-GET-ACCT-DATA"]
  p0["(entry)"] --> p9["1110-GET-XREF-DATA"]
  p0["(entry)"] --> p10["1200-GET-INTEREST-RATE"]
  p0["(entry)"] --> p11["1300-COMPUTE-INTEREST"]
  p0["(entry)"] --> p12["1400-COMPUTE-FEES"]
  p0["(entry)"] --> p13["9000-TCATBALF-CLOSE"]
  p0["(entry)"] --> p14["9100-XREFFILE-CLOSE"]
  p0["(entry)"] --> p15["9200-DISCGRP-CLOSE"]
  p0["(entry)"] --> p16["9300-ACCTFILE-CLOSE"]
  p0["(entry)"] --> p17["9400-TRANFILE-CLOSE"]
  p10["1200-GET-INTEREST-RATE"] --> p18["1200-A-GET-DEFAULT-INT-RATE"]
  p19["1300-B-WRITE-TX"] --> p20["Z-GET-DB2-FORMAT-TIMESTAMP"]
  p11["1300-COMPUTE-INTEREST"] --> p19["1300-B-WRITE-TX"]
```

## Records

### FD-TRAN-CAT-BAL-RECORD (50 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 17 | FD-TRAN-CAT-KEY | group |  |
| 0 | 11 | FD-TRANCAT-ACCT-ID | digits 11 |  |
| 11 | 2 | FD-TRANCAT-TYPE-CD | text 2 |  |
| 13 | 4 | FD-TRANCAT-CD | digits 4 |  |
| 17 | 33 | FD-FD-TRAN-CAT-DATA | text 33 |  |

### FD-XREFFILE-REC (50 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 16 | FD-XREF-CARD-NUM | text 16 |  |
| 16 | 9 | FD-XREF-CUST-NUM | digits 9 |  |
| 25 | 11 | FD-XREF-ACCT-ID | digits 11 |  |
| 36 | 14 | FD-XREF-FILLER | text 14 |  |

### FD-DISCGRP-REC (50 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 16 | FD-DISCGRP-KEY | group |  |
| 0 | 10 | FD-DIS-ACCT-GROUP-ID | text 10 |  |
| 10 | 2 | FD-DIS-TRAN-TYPE-CD | text 2 |  |
| 12 | 4 | FD-DIS-TRAN-CAT-CD | digits 4 |  |
| 16 | 34 | FD-DISCGRP-DATA | text 34 |  |

### FD-ACCTFILE-REC (300 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 11 | FD-ACCT-ID | digits 11 |  |
| 11 | 289 | FD-ACCT-DATA | text 289 |  |

### FD-TRANFILE-REC (350 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 16 | FD-TRANS-ID | text 16 |  |
| 16 | 334 | FD-ACCT-DATA | text 334 |  |

### TRAN-CAT-BAL-RECORD (50 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 17 | TRAN-CAT-KEY | group |  |
| 0 | 11 | TRANCAT-ACCT-ID | digits 11 |  |
| 11 | 2 | TRANCAT-TYPE-CD | text 2 |  |
| 13 | 4 | TRANCAT-CD | digits 4 |  |
| 17 | 11 | TRAN-CAT-BAL | zoned 9.2 |  |
| 28 | 22 | FILLER | text 22 |  |

### TCATBALF-STATUS (2 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 1 | TCATBALF-STAT1 | text 1 |  |
| 1 | 1 | TCATBALF-STAT2 | text 1 |  |

### CARD-XREF-RECORD (50 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 16 | XREF-CARD-NUM | text 16 |  |
| 16 | 9 | XREF-CUST-ID | digits 9 |  |
| 25 | 11 | XREF-ACCT-ID | digits 11 |  |
| 36 | 14 | FILLER | text 14 |  |

### XREFFILE-STATUS (2 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 1 | XREFFILE-STAT1 | text 1 |  |
| 1 | 1 | XREFFILE-STAT2 | text 1 |  |

### DIS-GROUP-RECORD (50 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 16 | DIS-GROUP-KEY | group |  |
| 0 | 10 | DIS-ACCT-GROUP-ID | text 10 |  |
| 10 | 2 | DIS-TRAN-TYPE-CD | text 2 |  |
| 12 | 4 | DIS-TRAN-CAT-CD | digits 4 |  |
| 16 | 6 | DIS-INT-RATE | zoned 4.2 |  |
| 22 | 28 | FILLER | text 28 |  |

### DISCGRP-STATUS (2 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 1 | DISCGRP-STAT1 | text 1 |  |
| 1 | 1 | DISCGRP-STAT2 | text 1 |  |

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

### ACCTFILE-STATUS (2 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 1 | ACCTFILE-STAT1 | text 1 |  |
| 1 | 1 | ACCTFILE-STAT2 | text 1 |  |

### TRAN-RECORD (350 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 16 | TRAN-ID | text 16 |  |
| 16 | 2 | TRAN-TYPE-CD | text 2 |  |
| 18 | 4 | TRAN-CAT-CD | digits 4 |  |
| 22 | 10 | TRAN-SOURCE | text 10 |  |
| 32 | 100 | TRAN-DESC | text 100 |  |
| 132 | 11 | TRAN-AMT | zoned 9.2 |  |
| 143 | 9 | TRAN-MERCHANT-ID | digits 9 |  |
| 152 | 50 | TRAN-MERCHANT-NAME | text 50 |  |
| 202 | 50 | TRAN-MERCHANT-CITY | text 50 |  |
| 252 | 10 | TRAN-MERCHANT-ZIP | text 10 |  |
| 262 | 16 | TRAN-CARD-NUM | text 16 |  |
| 278 | 26 | TRAN-ORIG-TS | text 26 |  |
| 304 | 26 | TRAN-PROC-TS | text 26 |  |
| 330 | 20 | FILLER | text 20 |  |

### TRANFILE-STATUS (2 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 1 | TRANFILE-STAT1 | text 1 |  |
| 1 | 1 | TRANFILE-STAT2 | text 1 |  |

### IO-STATUS (2 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 1 | IO-STAT1 | text 1 |  |
| 1 | 1 | IO-STAT2 | text 1 |  |

### TWO-BYTES-ALPHA (2 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 1 | TWO-BYTES-LEFT | text 1 |  |
| 1 | 1 | TWO-BYTES-RIGHT | text 1 |  |

### IO-STATUS-04 (4 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 1 | IO-STATUS-0401 | digits 1 |  |
| 1 | 3 | IO-STATUS-0403 | digits 3 |  |

### COBOL-TS (21 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 4 | COB-YYYY | text 4 |  |
| 4 | 2 | COB-MM | text 2 |  |
| 6 | 2 | COB-DD | text 2 |  |
| 8 | 2 | COB-HH | text 2 |  |
| 10 | 2 | COB-MIN | text 2 |  |
| 12 | 2 | COB-SS | text 2 |  |
| 14 | 2 | COB-MIL | text 2 |  |
| 16 | 5 | COB-REST | text 5 |  |

### FILLER (26 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 4 | DB2-YYYY | text 4 |  |
| 4 | 1 | DB2-STREEP-1 | text 1 |  |
| 5 | 2 | DB2-MM | text 2 |  |
| 7 | 1 | DB2-STREEP-2 | text 1 |  |
| 8 | 2 | DB2-DD | text 2 |  |
| 10 | 1 | DB2-STREEP-3 | text 1 |  |
| 11 | 2 | DB2-HH | text 2 |  |
| 13 | 1 | DB2-DOT-1 | text 1 |  |
| 14 | 2 | DB2-MIN | text 2 |  |
| 16 | 1 | DB2-DOT-2 | text 1 |  |
| 17 | 2 | DB2-SS | text 2 |  |
| 19 | 1 | DB2-DOT-3 | text 1 |  |
| 20 | 2 | DB2-MIL | digits 2 |  |
| 22 | 4 | DB2-REST | text 4 |  |

### WS-MISC-VARS (34 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 11 | WS-LAST-ACCT-NUM | text 11 |  |
| 11 | 11 | WS-MONTHLY-INT | zoned 9.2 |  |
| 22 | 11 | WS-TOTAL-INT | zoned 9.2 |  |
| 33 | 1 | WS-FIRST-TIME | text 1 |  |

### WS-COUNTERS (15 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 9 | WS-RECORD-COUNT | digits 9 |  |
| 9 | 6 | WS-TRANID-SUFFIX | digits 6 |  |

### EXTERNAL-PARMS (12 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 2 | PARM-LENGTH | comp 4 |  |
| 2 | 10 | PARM-DATE | text 10 |  |
