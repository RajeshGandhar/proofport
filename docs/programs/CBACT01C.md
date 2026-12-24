# CBACT01C

Written by `python -m reader`; do not edit.

## Files

| DD name | Organisation | Key | Length | Operations |
|---|---|---|--:|---|
| ACCTFILE | indexed | FD-ACCT-ID | 300 | read, open, close |
| OUTFILE | sequential |  | 107 | write, open |
| ARRYFILE | sequential |  | 110 | write, open |
| VBRCFILE | sequential |  | 80 | write, open |

## Paragraphs

| Paragraph | Statements | Branch outcomes |
|---|--:|--:|
| (entry) | 13 | 6 |
| 1000-ACCTFILE-GET-NEXT | 25 | 8 |
| 1100-DISPLAY-ACCT-RECORD | 13 | 0 |
| 1300-POPUL-ACCT-RECORD | 17 | 2 |
| 1350-WRITE-ACCT-RECORD | 7 | 2 |
| 1400-POPUL-ARRAY-RECORD | 8 | 0 |
| 1450-WRITE-ARRY-RECORD | 7 | 2 |
| 1500-POPUL-VBRC-RECORD | 8 | 0 |
| 1550-WRITE-VB1-RECORD | 9 | 2 |
| 1575-WRITE-VB2-RECORD | 9 | 2 |
| 0000-ACCTFILE-OPEN | 12 | 4 |
| 2000-OUTFILE-OPEN | 12 | 4 |
| 3000-ARRFILE-OPEN | 12 | 4 |
| 4000-VBRFILE-OPEN | 12 | 4 |
| 9000-ACCTFILE-CLOSE | 12 | 4 |
| 9999-ABEND-PROGRAM | 4 | 0 |
| 9910-DISPLAY-IO-STATUS | 10 | 2 |

## Control flow

Error reporting paragraphs are left out.

```mermaid
flowchart LR
  p0["(entry)"] --> p1["0000-ACCTFILE-OPEN"]
  p0["(entry)"] --> p2["1000-ACCTFILE-GET-NEXT"]
  p0["(entry)"] --> p3["2000-OUTFILE-OPEN"]
  p0["(entry)"] --> p4["3000-ARRFILE-OPEN"]
  p0["(entry)"] --> p5["4000-VBRFILE-OPEN"]
  p0["(entry)"] --> p6["9000-ACCTFILE-CLOSE"]
  p2["1000-ACCTFILE-GET-NEXT"] --> p7["1100-DISPLAY-ACCT-RECORD"]
  p2["1000-ACCTFILE-GET-NEXT"] --> p8["1300-POPUL-ACCT-RECORD"]
  p2["1000-ACCTFILE-GET-NEXT"] --> p9["1350-WRITE-ACCT-RECORD"]
  p2["1000-ACCTFILE-GET-NEXT"] --> p10["1400-POPUL-ARRAY-RECORD"]
  p2["1000-ACCTFILE-GET-NEXT"] --> p11["1450-WRITE-ARRY-RECORD"]
  p2["1000-ACCTFILE-GET-NEXT"] --> p12["1500-POPUL-VBRC-RECORD"]
  p2["1000-ACCTFILE-GET-NEXT"] --> p13["1550-WRITE-VB1-RECORD"]
  p2["1000-ACCTFILE-GET-NEXT"] --> p14["1575-WRITE-VB2-RECORD"]
  p8["1300-POPUL-ACCT-RECORD"] -->|call| p15["COBDATFT"]
```

## Records

### FD-ACCTFILE-REC (300 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 11 | FD-ACCT-ID | digits 11 |  |
| 11 | 289 | FD-ACCT-DATA | text 289 |  |

### OUT-ACCT-REC (107 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 11 | OUT-ACCT-ID | digits 11 |  |
| 11 | 1 | OUT-ACCT-ACTIVE-STATUS | text 1 |  |
| 12 | 12 | OUT-ACCT-CURR-BAL | zoned 10.2 |  |
| 24 | 12 | OUT-ACCT-CREDIT-LIMIT | zoned 10.2 |  |
| 36 | 12 | OUT-ACCT-CASH-CREDIT-LIMIT | zoned 10.2 |  |
| 48 | 10 | OUT-ACCT-OPEN-DATE | text 10 |  |
| 58 | 10 | OUT-ACCT-EXPIRAION-DATE | text 10 |  |
| 68 | 10 | OUT-ACCT-REISSUE-DATE | text 10 |  |
| 78 | 12 | OUT-ACCT-CURR-CYC-CREDIT | zoned 10.2 |  |
| 90 | 7 | OUT-ACCT-CURR-CYC-DEBIT | comp-3 10.2 |  |
| 97 | 10 | OUT-ACCT-GROUP-ID | text 10 |  |

### ARR-ARRAY-REC (110 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 11 | ARR-ACCT-ID | digits 11 |  |
| 11 | 19 | ARR-ACCT-BAL | group | repeats 5 times |
| 11 | 12 | ARR-ACCT-CURR-BAL | zoned 10.2 |  |
| 23 | 7 | ARR-ACCT-CURR-CYC-DEBIT | comp-3 10.2 |  |
| 106 | 4 | ARR-FILLER | text 4 |  |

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

### CODATECN-REC (80 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 21 | CODATECN-IN-REC | group |  |
| 0 | 1 | CODATECN-TYPE | text 1 |  |
| 1 | 20 | CODATECN-INP-DATE | text 20 |  |
| 1 | 20 | CODATECN-1INP | group | same bytes as CODATECN-INP-DATE |
| 1 | 4 | CODATECN-1YYYY | text 4 |  |
| 5 | 2 | CODATECN-1MM | text 2 |  |
| 7 | 2 | CODATECN-1DD | text 2 |  |
| 9 | 12 | CODATECN-1FIL | text 12 |  |
| 1 | 20 | CODATECN-2INP | group | same bytes as CODATECN-INP-DATE |
| 1 | 4 | CODATECN-1O-YYYY | text 4 |  |
| 5 | 1 | CODATECN-1I-S1 | text 1 |  |
| 6 | 2 | CODATECN-1MM | text 2 |  |
| 8 | 1 | CODATECN-1I-S2 | text 1 |  |
| 9 | 2 | CODATECN-2YY | text 2 |  |
| 11 | 10 | CODATECN-2FIL | text 10 |  |
| 21 | 21 | CODATECN-OUT-REC | group |  |
| 21 | 1 | CODATECN-OUTTYPE | text 1 |  |
| 22 | 20 | CODATECN-0UT-DATE | text 20 |  |
| 22 | 20 | CODATECN-1OUT | group | same bytes as CODATECN-0UT-DATE |
| 22 | 4 | CODATECN-1O-YYYY | text 4 |  |
| 26 | 1 | CODATECN-1O-S1 | text 1 |  |
| 27 | 2 | CODATECN-1O-MM | text 2 |  |
| 29 | 1 | CODATECN-1O-S2 | text 1 |  |
| 30 | 2 | CODATECN-1O-DD | text 2 |  |
| 32 | 10 | CODATECN-1OFIL | text 10 |  |
| 22 | 20 | CODATECN-2OUT | group | same bytes as CODATECN-0UT-DATE |
| 22 | 4 | CODATECN-2O-YYYY | text 4 |  |
| 26 | 2 | CODATECN-2O-MM | text 2 |  |
| 28 | 2 | CODATECN-2O-DD | text 2 |  |
| 30 | 12 | CODATECN-2OFIL | text 12 |  |
| 42 | 38 | CODATECN-ERROR-MSG | text 38 |  |

### ACCTFILE-STATUS (2 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 1 | ACCTFILE-STAT1 | text 1 |  |
| 1 | 1 | ACCTFILE-STAT2 | text 1 |  |

### OUTFILE-STATUS (2 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 1 | OUTFILE-STAT1 | text 1 |  |
| 1 | 1 | OUTFILE-STAT2 | text 1 |  |

### ARRYFILE-STATUS (2 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 1 | ARRYFILE-STAT1 | text 1 |  |
| 1 | 1 | ARRYFILE-STAT2 | text 1 |  |

### VBRCFILE-STATUS (2 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 1 | VBRCFILE-STAT1 | text 1 |  |
| 1 | 1 | VBRCFILE-STAT2 | text 1 |  |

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

### VBRC-REC1 (12 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 11 | VB1-ACCT-ID | digits 11 |  |
| 11 | 1 | VB1-ACCT-ACTIVE-STATUS | text 1 |  |

### VBRC-REC2 (39 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 11 | VB2-ACCT-ID | digits 11 |  |
| 11 | 12 | VB2-ACCT-CURR-BAL | zoned 10.2 |  |
| 23 | 12 | VB2-ACCT-CREDIT-LIMIT | zoned 10.2 |  |
| 35 | 4 | VB2-ACCT-REISSUE-YYYY | text 4 |  |

### WS-ACCT-REISSUE-DATE (10 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 4 | WS-ACCT-REISSUE-YYYY | text 4 |  |
| 4 | 1 | WS-FILLER-1 | text 1 |  |
| 5 | 2 | WS-ACCT-REISSUE-MM | text 2 |  |
| 7 | 1 | WS-FILLER-2 | text 1 |  |
| 8 | 2 | WS-ACCT-REISSUE-DD | text 2 |  |
