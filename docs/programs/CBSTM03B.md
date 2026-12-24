# CBSTM03B

Written by `python -m reader`; do not edit.

## Files

| DD name | Organisation | Key | Length | Operations |
|---|---|---|--:|---|
| TRNXFILE | indexed | FD-TRNXS-ID | 350 | open, read, close |
| XREFFILE | indexed | FD-XREF-CARD-NUM | 50 | open, read, close |
| CUSTFILE | indexed | FD-CUST-ID | 500 | open, read, close |
| ACCTFILE | indexed | FD-ACCT-ID | 300 | open, read, close |

## Paragraphs

| Paragraph | Statements | Branch outcomes |
|---|--:|--:|
| 0000-START | 6 | 5 |
| 9999-GOBACK | 1 | 0 |
| 1000-TRNXFILE-PROC | 9 | 6 |
| 1900-EXIT | 1 | 0 |
| 1999-EXIT | 1 | 0 |
| 2000-XREFFILE-PROC | 9 | 6 |
| 2900-EXIT | 1 | 0 |
| 2999-EXIT | 1 | 0 |
| 3000-CUSTFILE-PROC | 10 | 6 |
| 3900-EXIT | 1 | 0 |
| 3999-EXIT | 1 | 0 |
| 4000-ACCTFILE-PROC | 10 | 6 |
| 4900-EXIT | 1 | 0 |
| 4999-EXIT | 1 | 0 |

## Control flow

Error reporting paragraphs are left out.

```mermaid
flowchart LR
  p0["0000-START"] -->|go to| p1["9999-GOBACK"]
  p0["0000-START"] --> p2["1000-TRNXFILE-PROC"]
  p0["0000-START"] --> p3["2000-XREFFILE-PROC"]
  p0["0000-START"] --> p4["3000-CUSTFILE-PROC"]
  p0["0000-START"] --> p5["4000-ACCTFILE-PROC"]
  p2["1000-TRNXFILE-PROC"] -->|go to| p6["1900-EXIT"]
  p3["2000-XREFFILE-PROC"] -->|go to| p7["2900-EXIT"]
  p4["3000-CUSTFILE-PROC"] -->|go to| p8["3900-EXIT"]
  p5["4000-ACCTFILE-PROC"] -->|go to| p9["4900-EXIT"]
```

## Records

### FD-TRNXFILE-REC (350 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 32 | FD-TRNXS-ID | group |  |
| 0 | 16 | FD-TRNX-CARD | text 16 |  |
| 16 | 16 | FD-TRNX-ID | text 16 |  |
| 32 | 318 | FD-ACCT-DATA | text 318 |  |

### FD-XREFFILE-REC (50 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 16 | FD-XREF-CARD-NUM | text 16 |  |
| 16 | 34 | FD-XREF-DATA | text 34 |  |

### FD-CUSTFILE-REC (500 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 9 | FD-CUST-ID | text 9 |  |
| 9 | 491 | FD-CUST-DATA | text 491 |  |

### FD-ACCTFILE-REC (300 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 11 | FD-ACCT-ID | digits 11 |  |
| 11 | 289 | FD-ACCT-DATA | text 289 |  |

### TRNXFILE-STATUS (2 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 1 | TRNXFILE-STAT1 | text 1 |  |
| 1 | 1 | TRNXFILE-STAT2 | text 1 |  |

### XREFFILE-STATUS (2 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 1 | XREFFILE-STAT1 | text 1 |  |
| 1 | 1 | XREFFILE-STAT2 | text 1 |  |

### CUSTFILE-STATUS (2 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 1 | CUSTFILE-STAT1 | text 1 |  |
| 1 | 1 | CUSTFILE-STAT2 | text 1 |  |

### ACCTFILE-STATUS (2 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 1 | ACCTFILE-STAT1 | text 1 |  |
| 1 | 1 | ACCTFILE-STAT2 | text 1 |  |

### LK-M03B-AREA (1040 bytes)

| Offset | Length | Field | Type | Notes |
|--:|--:|---|---|---|
| 0 | 8 | LK-M03B-DD | text 8 |  |
| 8 | 1 | LK-M03B-OPER | text 1 |  |
| 9 | 2 | LK-M03B-RC | text 2 |  |
| 11 | 25 | LK-M03B-KEY | text 25 |  |
| 36 | 4 | LK-M03B-KEY-LN | zoned 4 |  |
| 40 | 1000 | LK-M03B-FLDT | text 1000 |  |
