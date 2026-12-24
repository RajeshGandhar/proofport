# CBTRN03C

Written by `python -m reader`; do not edit.

## Files

| DD name | Organisation | Key | Length | Operations |
|---|---|---|--:|---|
| TRANFILE | sequential |  | 350 | read, open, close |
| CARDXREF | indexed | FD-XREF-CARD-NUM | 50 | open, read, close |
| TRANTYPE | indexed | FD-TRAN-TYPE | 60 | open, read, close |
| TRANCATG | indexed | FD-TRAN-CAT-KEY | 60 | open, read, close |
| TRANREPT | sequential |  | 133 | write, open, close |
| DATEPARM | sequential |  | 80 | read, open, close |

## Paragraphs

| Paragraph | Statements | Branch outcomes |
|---|--:|--:|
| (entry) | 41 | 12 |
| 0550-DATEPARM-READ | 13 | 7 |
| 1000-TRANFILE-GET-NEXT | 14 | 7 |
| 1100-WRITE-TRANSACTION-REPORT | 11 | 4 |
| 1110-WRITE-PAGE-TOTALS | 10 | 0 |
| 1120-WRITE-ACCOUNT-TOTALS | 9 | 0 |
| 1110-WRITE-GRAND-TOTALS | 4 | 0 |
| 1120-WRITE-HEADERS | 13 | 0 |
| 1111-WRITE-REPORT-REC | 11 | 4 |
| 1120-WRITE-DETAIL | 13 | 0 |
| 0000-TRANFILE-OPEN | 12 | 4 |
| 0100-REPTFILE-OPEN | 12 | 4 |
| 0200-CARDXREF-OPEN | 12 | 4 |
| 0300-TRANTYPE-OPEN | 12 | 4 |
| 0400-TRANCATG-OPEN | 12 | 4 |
| 0500-DATEPARM-OPEN | 12 | 4 |
| 1500-A-LOOKUP-XREF | 6 | 2 |
| 1500-B-LOOKUP-TRANTYPE | 6 | 2 |
| 1500-C-LOOKUP-TRANCATG | 6 | 2 |
| 9000-TRANFILE-CLOSE | 12 | 4 |
| 9100-REPTFILE-CLOSE | 12 | 4 |
| 9200-CARDXREF-CLOSE | 12 | 4 |
| 9300-TRANTYPE-CLOSE | 12 | 4 |
| 9400-TRANCATG-CLOSE | 12 | 4 |
| 9500-DATEPARM-CLOSE | 12 | 4 |
| 9999-ABEND-PROGRAM | 4 | 0 |
| 9910-DISPLAY-IO-STATUS | 10 | 2 |

## Control flow

Error reporting paragraphs are left out.

```mermaid
flowchart LR
  p0["(entry)"] -->|next sentence| p1["after the next period"]
  p0["(entry)"] --> p2["0000-TRANFILE-OPEN"]
  p0["(entry)"] --> p3["0100-REPTFILE-OPEN"]
  p0["(entry)"] --> p4["0200-CARDXREF-OPEN"]
  p0["(entry)"] --> p5["0300-TRANTYPE-OPEN"]
  p0["(entry)"] --> p6["0400-TRANCATG-OPEN"]
  p0["(entry)"] --> p7["0500-DATEPARM-OPEN"]
  p0["(entry)"] --> p8["0550-DATEPARM-READ"]
  p0["(entry)"] --> p9["1000-TRANFILE-GET-NEXT"]
  p0["(entry)"] --> p10["1100-WRITE-TRANSACTION-REPORT"]
  p0["(entry)"] --> p11["1110-WRITE-GRAND-TOTALS"]
  p0["(entry)"] --> p12["1110-WRITE-PAGE-TOTALS"]
  p0["(entry)"] --> p13["1120-WRITE-ACCOUNT-TOTALS"]
  p0["(entry)"] --> p14["1500-A-LOOKUP-XREF"]
  p0["(entry)"] --> p15["1500-B-LOOKUP-TRANTYPE"]
  p0["(entry)"] --> p16["1500-C-LOOKUP-TRANCATG"]
  p0["(entry)"] --> p17["9000-TRANFILE-CLOSE"]
  p0["(entry)"] --> p18["9100-REPTFILE-CLOSE"]
  p0["(entry)"] --> p19["9200-CARDXREF-CLOSE"]
  p0["(entry)"] --> p20["9300-TRANTYPE-CLOSE"]
  p0["(entry)"] --> p21["9400-TRANCATG-CLOSE"]
  p0["(entry)"] --> p22["9500-DATEPARM-CLOSE"]
  p10["1100-WRITE-TRANSACTION-REPORT"] --> p12["1110-WRITE-PAGE-TOTALS"]
  p10["1100-WRITE-TRANSACTION-REPORT"] --> p23["1120-WRITE-DETAIL"]
  p10["1100-WRITE-TRANSACTION-REPORT"] --> p24["1120-WRITE-HEADERS"]
  p11["1110-WRITE-GRAND-TOTALS"] --> p25["1111-WRITE-REPORT-REC"]
  p12["1110-WRITE-PAGE-TOTALS"] --> p25["1111-WRITE-REPORT-REC"]
  p13["1120-WRITE-ACCOUNT-TOTALS"] --> p25["1111-WRITE-REPORT-REC"]
  p23["1120-WRITE-DETAIL"] --> p25["1111-WRITE-REPORT-REC"]
  p24["1120-WRITE-HEADERS"] --> p25["1111-WRITE-REPORT-REC"]
```

## Records

### FD-TRANFILE-REC (350 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 304 | FD-TRANS-DATA | text 304 |  |
| 304 | 26 | FD-TRAN-PROC-TS | text 26 |  |
| 330 | 20 | FD-FILLER | text 20 |  |

### FD-CARDXREF-REC (50 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 16 | FD-XREF-CARD-NUM | text 16 |  |
| 16 | 34 | FD-XREF-DATA | text 34 |  |

### FD-TRANTYPE-REC (60 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 2 | FD-TRAN-TYPE | text 2 |  |
| 2 | 58 | FD-TRAN-DATA | text 58 |  |

### FD-TRAN-CAT-RECORD (60 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 6 | FD-TRAN-CAT-KEY | group |  |
| 0 | 2 | FD-TRAN-TYPE-CD | text 2 |  |
| 2 | 4 | FD-TRAN-CAT-CD | digits 4 |  |
| 6 | 54 | FD-TRAN-CAT-DATA | text 54 |  |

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

### CARDXREF-STATUS (2 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 1 | CARDXREF-STAT1 | text 1 |  |
| 1 | 1 | CARDXREF-STAT2 | text 1 |  |

### TRAN-TYPE-RECORD (60 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 2 | TRAN-TYPE | text 2 |  |
| 2 | 50 | TRAN-TYPE-DESC | text 50 |  |
| 52 | 8 | FILLER | text 8 |  |

### TRANTYPE-STATUS (2 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 1 | TRANTYPE-STAT1 | text 1 |  |
| 1 | 1 | TRANTYPE-STAT2 | text 1 |  |

### TRAN-CAT-RECORD (60 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 6 | TRAN-CAT-KEY | group |  |
| 0 | 2 | TRAN-TYPE-CD | text 2 |  |
| 2 | 4 | TRAN-CAT-CD | digits 4 |  |
| 6 | 50 | TRAN-CAT-TYPE-DESC | text 50 |  |
| 56 | 4 | FILLER | text 4 |  |

### TRANCATG-STATUS (2 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 1 | TRANCATG-STAT1 | text 1 |  |
| 1 | 1 | TRANCATG-STAT2 | text 1 |  |

### REPORT-NAME-HEADER (115 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 38 | REPT-SHORT-NAME | text 38 |  |
| 38 | 41 | REPT-LONG-NAME | text 41 |  |
| 79 | 12 | REPT-DATE-HEADER | text 12 |  |
| 91 | 10 | REPT-START-DATE | text 10 |  |
| 101 | 4 | FILLER | text 4 |  |
| 105 | 10 | REPT-END-DATE | text 10 |  |

### TRANSACTION-DETAIL-REPORT (114 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 16 | TRAN-REPORT-TRANS-ID | text 16 |  |
| 16 | 1 | FILLER | text 1 |  |
| 17 | 11 | TRAN-REPORT-ACCOUNT-ID | text 11 |  |
| 28 | 1 | FILLER | text 1 |  |
| 29 | 2 | TRAN-REPORT-TYPE-CD | text 2 |  |
| 31 | 1 | FILLER | text 1 |  |
| 32 | 15 | TRAN-REPORT-TYPE-DESC | text 15 |  |
| 47 | 1 | FILLER | text 1 |  |
| 48 | 4 | TRAN-REPORT-CAT-CD | digits 4 |  |
| 52 | 1 | FILLER | text 1 |  |
| 53 | 29 | TRAN-REPORT-CAT-DESC | text 29 |  |
| 82 | 1 | FILLER | text 1 |  |
| 83 | 10 | TRAN-REPORT-SOURCE | text 10 |  |
| 93 | 4 | FILLER | text 4 |  |
| 97 | 15 | TRAN-REPORT-AMT | text 15 |  |
| 112 | 2 | FILLER | text 2 |  |

### TRANSACTION-HEADER-1 (114 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 17 | FILLER | text 17 |  |
| 17 | 12 | FILLER | text 12 |  |
| 29 | 19 | FILLER | text 19 |  |
| 48 | 35 | FILLER | text 35 |  |
| 83 | 14 | FILLER | text 14 |  |
| 97 | 1 | FILLER | text 1 |  |
| 98 | 16 | FILLER | text 16 |  |

### REPORT-PAGE-TOTALS (112 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 11 | FILLER | text 11 |  |
| 11 | 86 | FILLER | text 86 |  |
| 97 | 15 | REPT-PAGE-TOTAL | text 15 |  |

### REPORT-ACCOUNT-TOTALS (112 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 13 | FILLER | text 13 |  |
| 13 | 84 | FILLER | text 84 |  |
| 97 | 15 | REPT-ACCOUNT-TOTAL | text 15 |  |

### REPORT-GRAND-TOTALS (112 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 11 | FILLER | text 11 |  |
| 11 | 86 | FILLER | text 86 |  |
| 97 | 15 | REPT-GRAND-TOTAL | text 15 |  |

### TRANREPT-STATUS (2 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 1 | REPTFILE-STAT1 | text 1 |  |
| 1 | 1 | REPTFILE-STAT2 | text 1 |  |

### DATEPARM-STATUS (2 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 1 | DATEPARM-STAT1 | text 1 |  |
| 1 | 1 | DATEPARM-STAT2 | text 1 |  |

### WS-DATEPARM-RECORD (21 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 10 | WS-START-DATE | text 10 |  |
| 10 | 1 | FILLER | text 1 |  |
| 11 | 10 | WS-END-DATE | text 10 |  |

### WS-REPORT-VARS (190 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 1 | WS-FIRST-TIME | text 1 |  |
| 1 | 5 | WS-LINE-COUNTER | comp-3 9 |  |
| 6 | 2 | WS-PAGE-SIZE | comp-3 3 |  |
| 8 | 133 | WS-BLANK-LINE | text 133 |  |
| 141 | 11 | WS-PAGE-TOTAL | zoned 9.2 |  |
| 152 | 11 | WS-ACCOUNT-TOTAL | zoned 9.2 |  |
| 163 | 11 | WS-GRAND-TOTAL | zoned 9.2 |  |
| 174 | 16 | WS-CURR-CARD-NUM | text 16 |  |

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
