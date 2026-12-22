# As-is order fulfillment map

Input: `practice-data.csv` (SHA-256 `742c70704c7e`), 160 records (synthetic practice data).

```mermaid
flowchart LR
  S0["Received<br/>38 orders<br/>Median 12 h<br/>Exceptions 34 (89%)<br/>Owners A:16, B:15, C:7"]
  S1["Processing<br/>40 orders<br/>Median 11.5 h<br/>Exceptions 17 (42%)<br/>Owners A:13, B:9, C:18"]
  S2["Shipped<br/>44 orders<br/>Median 11 h<br/>Exceptions 29 (66%)<br/>Owners A:15, B:17, C:12"]
  S3["Complete<br/>38 orders<br/>Median 10 h<br/>Exceptions 25 (66%)<br/>Owners A:13, B:15, C:10"]
  S0 -->|handoff| S1
  S1 -->|handoff| S2
  S2 -->|handoff| S3
```

Stage order is **assumed** (the data is one snapshot row per order, with no timestamps). Every stage is worked by several teams, so each arrow is a handoff in the stage sequence, and the owner can change at any of them.

## Stage summary

| Stage | Orders | Median hours | Mean hours | Orders with exception | Exception types |
|---|---|---|---|---|---|
| received | 38 | 12 | 11.5 | 34 (89%) | delayed 18, missing detail 16 |
| processing | 40 | 11.5 | 10.5 | 17 (42%) | delayed 9, missing detail 8 |
| shipped | 44 | 11 | 10.8 | 29 (66%) | delayed 15, missing detail 14 |
| complete | 38 | 10 | 9.9 | 25 (66%) | missing detail 14, delayed 11 |

## Orders by stage and owner

| Stage | Team A | Team B | Team C |
|---|---|---|---|
| received | 16 | 15 | 7 |
| processing | 13 | 9 | 18 |
| shipped | 15 | 17 | 12 |
| complete | 13 | 15 | 10 |

## Observations

- 105 of 160 orders (66%) carry an exception.
- Highest exception rate: **received** (89%).
- No stage has a single owner, so responsibility at each stage is not clear-cut in this data.
- These are descriptions of one snapshot and do not show causes.

Records not placed on the map (blank or unknown stage): 0
