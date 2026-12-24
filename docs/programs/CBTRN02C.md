# CBTRN02C

Written by `python -m reader`; do not edit.

## Files

| DD name | Organisation | Key | Length | Operations |
|---|---|---|--:|---|
| DALYTRAN | sequential |  | 350 | open, read, close |
| TRANFILE | indexed | FD-TRANS-ID | 350 | open, write, close |
| XREFFILE | indexed | FD-XREF-CARD-NUM | 50 | open, read, close |
| DALYREJS | sequential |  | 430 | open, write, close |
| ACCTFILE | indexed | FD-ACCT-ID | 300 | open, read, rewrite, close |
| TCATBALF | indexed | FD-TRAN-CAT-KEY | 50 | open, read, write, rewrite, close |

## Paragraphs

| Paragraph | Statements | Branch outcomes |
|---|--:|--:|
| (entry) | 31 | 10 |
| 0000-DALYTRAN-OPEN | 12 | 4 |
| 0100-TRANFILE-OPEN | 12 | 4 |
| 0200-XREFFILE-OPEN | 12 | 4 |
| 0300-DALYREJS-OPEN | 12 | 4 |
| 0400-ACCTFILE-OPEN | 12 | 4 |
| 0500-TCATBALF-OPEN | 12 | 4 |
| 1000-DALYTRAN-GET-NEXT | 15 | 8 |
| 1500-VALIDATE-TRAN | 5 | 2 |
| 1500-A-LOOKUP-XREF | 6 | 2 |
| 1500-B-LOOKUP-ACCT | 14 | 6 |
| 2000-POST-TRANSACTION | 18 | 0 |
| 2500-WRITE-REJECT-REC | 14 | 4 |
| 2700-UPDATE-TCATBAL | 20 | 8 |
| 2700-A-CREATE-TCATBAL-REC | 15 | 4 |
| 2700-B-UPDATE-TCATBAL-REC | 11 | 4 |
| 2800-UPDATE-ACCOUNT-REC | 8 | 4 |
| 2900-WRITE-TRANSACTION-FILE | 12 | 4 |
| 9000-DALYTRAN-CLOSE | 12 | 4 |
| 9100-TRANFILE-CLOSE | 12 | 4 |
| 9200-XREFFILE-CLOSE | 12 | 4 |
| 9300-DALYREJS-CLOSE | 12 | 4 |
| 9400-ACCTFILE-CLOSE | 12 | 4 |
| 9500-TCATBALF-CLOSE | 12 | 4 |
| Z-GET-DB2-FORMAT-TIMESTAMP | 12 | 0 |
| 9999-ABEND-PROGRAM | 4 | 0 |
| 9910-DISPLAY-IO-STATUS | 10 | 2 |

## Control flow

Error reporting paragraphs are left out.

```mermaid
flowchart LR
  p0["(entry)"] --> p1["0000-DALYTRAN-OPEN"]
  p0["(entry)"] --> p2["0100-TRANFILE-OPEN"]
  p0["(entry)"] --> p3["0200-XREFFILE-OPEN"]
  p0["(entry)"] --> p4["0300-DALYREJS-OPEN"]
  p0["(entry)"] --> p5["0400-ACCTFILE-OPEN"]
  p0["(entry)"] --> p6["0500-TCATBALF-OPEN"]
  p0["(entry)"] --> p7["1000-DALYTRAN-GET-NEXT"]
  p0["(entry)"] --> p8["1500-VALIDATE-TRAN"]
  p0["(entry)"] --> p9["2000-POST-TRANSACTION"]
  p0["(entry)"] --> p10["2500-WRITE-REJECT-REC"]
  p0["(entry)"] --> p11["9000-DALYTRAN-CLOSE"]
  p0["(entry)"] --> p12["9100-TRANFILE-CLOSE"]
  p0["(entry)"] --> p13["9200-XREFFILE-CLOSE"]
  p0["(entry)"] --> p14["9300-DALYREJS-CLOSE"]
  p0["(entry)"] --> p15["9400-ACCTFILE-CLOSE"]
  p0["(entry)"] --> p16["9500-TCATBALF-CLOSE"]
  p8["1500-VALIDATE-TRAN"] --> p17["1500-A-LOOKUP-XREF"]
  p8["1500-VALIDATE-TRAN"] --> p18["1500-B-LOOKUP-ACCT"]
  p9["2000-POST-TRANSACTION"] --> p19["2700-UPDATE-TCATBAL"]
  p9["2000-POST-TRANSACTION"] --> p20["2800-UPDATE-ACCOUNT-REC"]
  p9["2000-POST-TRANSACTION"] --> p21["2900-WRITE-TRANSACTION-FILE"]
  p9["2000-POST-TRANSACTION"] --> p22["Z-GET-DB2-FORMAT-TIMESTAMP"]
  p19["2700-UPDATE-TCATBAL"] --> p23["2700-A-CREATE-TCATBAL-REC"]
  p19["2700-UPDATE-TCATBAL"] --> p24["2700-B-UPDATE-TCATBAL-REC"]
```

## Records

### FD-TRAN-RECORD (350 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 16 | FD-TRAN-ID | text 16 |  |
| 16 | 334 | FD-CUST-DATA | text 334 |  |

### FD-TRANFILE-REC (350 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 16 | FD-TRANS-ID | text 16 |  |
| 16 | 334 | FD-ACCT-DATA | text 334 |  |

### FD-XREFFILE-REC (50 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 16 | FD-XREF-CARD-NUM | text 16 |  |
| 16 | 34 | FD-XREF-DATA | text 34 |  |

### FD-REJS-RECORD (430 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 350 | FD-REJECT-RECORD | text 350 |  |
| 350 | 80 | FD-VALIDATION-TRAILER | text 80 |  |

### FD-ACCTFILE-REC (300 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 11 | FD-ACCT-ID | digits 11 |  |
| 11 | 289 | FD-ACCT-DATA | text 289 |  |

### FD-TRAN-CAT-BAL-RECORD (50 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 17 | FD-TRAN-CAT-KEY | group |  |
| 0 | 11 | FD-TRANCAT-ACCT-ID | digits 11 |  |
| 11 | 2 | FD-TRANCAT-TYPE-CD | text 2 |  |
| 13 | 4 | FD-TRANCAT-CD | digits 4 |  |
| 17 | 33 | FD-FD-TRAN-CAT-DATA | text 33 |  |

### DALYTRAN-RECORD (350 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 16 | DALYTRAN-ID | text 16 |  |
| 16 | 2 | DALYTRAN-TYPE-CD | text 2 |  |
| 18 | 4 | DALYTRAN-CAT-CD | digits 4 |  |
| 22 | 10 | DALYTRAN-SOURCE | text 10 |  |
| 32 | 100 | DALYTRAN-DESC | text 100 |  |
| 132 | 11 | DALYTRAN-AMT | zoned 9.2 |  |
| 143 | 9 | DALYTRAN-MERCHANT-ID | digits 9 |  |
| 152 | 50 | DALYTRAN-MERCHANT-NAME | text 50 |  |
| 202 | 50 | DALYTRAN-MERCHANT-CITY | text 50 |  |
| 252 | 10 | DALYTRAN-MERCHANT-ZIP | text 10 |  |
| 262 | 16 | DALYTRAN-CARD-NUM | text 16 |  |
| 278 | 26 | DALYTRAN-ORIG-TS | text 26 |  |
| 304 | 26 | DALYTRAN-PROC-TS | text 26 |  |
| 330 | 20 | FILLER | text 20 |  |

### DALYTRAN-STATUS (2 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 1 | DALYTRAN-STAT1 | text 1 |  |
| 1 | 1 | DALYTRAN-STAT2 | text 1 |  |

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

### DALYREJS-STATUS (2 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 1 | DALYREJS-STAT1 | text 1 |  |
| 1 | 1 | DALYREJS-STAT2 | text 1 |  |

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

### REJECT-RECORD (430 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 350 | REJECT-TRAN-DATA | text 350 |  |
| 350 | 80 | VALIDATION-TRAILER | text 80 |  |

### WS-VALIDATION-TRAILER (80 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 4 | WS-VALIDATION-FAIL-REASON | digits 4 |  |
| 4 | 76 | WS-VALIDATION-FAIL-REASON-DESC | text 76 |  |

### WS-COUNTERS (29 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 9 | WS-TRANSACTION-COUNT | digits 9 |  |
| 9 | 9 | WS-REJECT-COUNT | digits 9 |  |
| 18 | 11 | WS-TEMP-BAL | zoned 9.2 |  |

### WS-FLAGS (1 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 1 | WS-CREATE-TRANCAT-REC | text 1 |  |
