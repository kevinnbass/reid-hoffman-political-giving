# FLOOR 1: Reid Hoffman's political giving that BOTH frozen counts carry (R-334; built from local frozen files only)

The floor is the set of gift lines that both count_A/with_states and count_B/with_states count (counted 1), as the same line (same layer and line_key;
the 27 pairs of PAIRED_BY_SOURCE.tsv by their source row), with the same amount to the cent and the same category (ADDENDUM_6_AND_FLOOR_1).

**Floor: 150,936,624.29 in 1,127 lines (1,091 gift lines above zero and 36 refund lines netted).**

## The tie to both counts (to the cent)
```
A: 152,964,524.29 (A counted lines, 1,139) - 2,027,900.00 (A lines outside the floor, 12: 2,027,400.00 in 11 lines A alone counts or reads differently + 500.00 in 1 line both count, held out) = 150,936,624.29
   floor: 150,936,624.29 (1,127 lines)
B: 151,155,924.29 (B counted lines, 1,147) - 219,300.00 (B lines outside the floor, 20: 218,800.00 in 19 lines B alone counts or reads differently + 500.00 in 1 line both count, held out) = 150,936,624.29
   the line both count, held out: state_CA 2832723:1:581:A 2022-03-11 500.00 David Chiu for City Attorney 2022 (possible second report, shared by both counts)
```
Tie: HOLDS.

Each compared with the reconciler (compare/reconcile_1/FOR_THE_SUPERVISOR.md and DIFFERENCES.tsv):
- A total 152,964,524.29: the reconciler printed A 152,964,524.29: equal.
- B total 151,155,924.29: the reconciler printed B 151,155,924.29: equal.
- A outside minus B outside = 1,808,600.00; the A-minus-B column of DIFFERENCES.tsv sums to 1,808,600.00: equal.
- The reconciler's total after its DRAFT rulings, 152,616,224.29, less the floor = 1,679,600.00: K2 1,510,800.00 (B never wrote the NC rows), K4 100,000.00 (DGA Victory Fund MN, now HELD OUT by the owner), K5 10,000.00 (VT, B only), the city tables after 6.6b 50,000.00 (HELD OUT), and K1 8,300.00 (both count the two ActBlue lines once, but in different categories, so they are outside the floor), and the shared line held out 500.00 = 1,679,600.00.

## Outside the floor, by cause (outside_the_floor.tsv; causes as DIFFERENCES.tsv names them)
| cause | A lines | A dollars | B lines | B dollars | A minus B | DIFFERENCES.tsv A minus B for the cause |
|---|---|---|---|---|---|---|
| K1 | 4 | 16,600.00 | 2 | 8,300.00 | 8,300.00 | 8,300.00 |
| K2 | 5 | 1,510,800.00 | 0 | 0.00 | 1,510,800.00 | 1,510,800.00 |
| K3 | 2 | 500,000.00 | 0 | 0.00 | 500,000.00 | 500,000.00 |
| K4 | 0 | 0.00 | 1 | 100,000.00 | -100,000.00 | -100,000.00 |
| K5 | 0 | 0.00 | 1 | 10,000.00 | -10,000.00 | -10,000.00 |
| K6 | 0 | 0.00 | 15 | 100,500.00 | -100,500.00 | -100,500.00 |
| POSSIBLE_SECOND_REPORT_SHARED | 1 | 500.00 | 1 | 500.00 | 0.00 | 0.00 |
| all | 12 | 2,027,900.00 | 20 | 219,300.00 | 1,808,600.00 | 1,808,600.00 (all 13 causes; K7 to K13 move no dollar) |

## By layer
| layer | gift lines | dollars (net) | share of the floor |
|---|---|---|---|
| federal (FEC bulk, e-filings, API, Form 5) | 827 | 113,762,190.32 | 75.4% |
| IRS Form 8872 (527 organizations) | 31 | 5,110,399.00 | 3.4% |
| states | 233 | 32,064,034.97 | 21.2% |
| city tables | 0 | 0.00 | 0.0% |

## By colour (side)
| colour | gift lines | dollars (net) | share |
|---|---|---|---|
| blue | 964 | 137,525,794.88 | 91.1% |
| red | 15 | 970,304.41 | 0.6% |
| grey | 112 | 12,440,525.00 | 8.2% |

Colour rule (lines.tsv colour_rule): BOTH_AGREE 1097; OWNER_TABLE_6_8 30 lines.

## By category
| category | gift lines | dollars (net) | blue | red | grey |
|---|---|---|---|---|---|
| super_pacs | 73 | 59,806,385.00 | 54,131,385.00 | 650,000.00 | 5,025,000.00 |
| hybrid_pacs | 77 | 36,826,623.86 | 36,536,623.86 | 250,000.00 | 40,000.00 |
| state_WI | 27 | 24,105,000.00 | 24,105,000.00 | 0.00 | 0.00 |
| joint | 75 | 6,904,171.62 | 6,884,171.62 | 20,000.00 | 0.00 |
| irs_527 | 31 | 5,110,399.00 | 1,559,999.00 | 0.00 | 3,550,400.00 |
| own_spending | 8 | 4,514,212.00 | 4,514,212.00 | 0.00 | 0.00 |
| party | 86 | 3,341,799.84 | 3,306,799.84 | 10,000.00 | 25,000.00 |
| state_PA | 8 | 2,213,200.00 | 2,213,200.00 | 0.00 | 0.00 |
| state_CA | 49 | 1,680,200.00 | 0.00 | 0.00 | 1,680,200.00 |
| candidates | 423 | 1,365,648.00 | 1,333,848.00 | 13,900.00 | 17,900.00 |
| state_CO | 43 | 1,029,930.00 | 14,030.00 | 0.00 | 1,015,900.00 |
| state_NC | 8 | 974,800.00 | 974,800.00 | 0.00 | 0.00 |
| state_VA | 6 | 653,000.00 | 253,000.00 | 0.00 | 400,000.00 |
| not_in_master | 1 | 500,000.00 | 0.00 | 0.00 | 500,000.00 |
| state_NY | 12 | 356,150.00 | 206,150.00 | 0.00 | 150,000.00 |
| pacs | 15 | 303,400.00 | 292,800.00 | 2,900.00 | 7,700.00 |
| state_IA | 2 | 300,000.00 | 300,000.00 | 0.00 | 0.00 |
| state_OH | 20 | 286,304.97 | 272,600.56 | 13,704.41 | 0.00 |
| not_mapped | 68 | 199,700.00 | 199,700.00 | 0.00 | 0.00 |
| state_NJ | 7 | 137,300.00 | 120,500.00 | 3,800.00 | 13,000.00 |
| state_OR | 2 | 100,000.00 | 100,000.00 | 0.00 | 0.00 |
| state_MI | 7 | 81,250.00 | 72,925.00 | 0.00 | 8,325.00 |
| state_GA | 6 | 77,300.00 | 76,300.00 | 0.00 | 1,000.00 |
| state_MD | 5 | 13,800.00 | 13,800.00 | 0.00 | 0.00 |
| state_AZ | 5 | 12,700.00 | 12,700.00 | 0.00 | 0.00 |
| state_RI | 10 | 9,500.00 | 9,000.00 | 0.00 | 500.00 |
| state_MA | 7 | 9,500.00 | 3,500.00 | 6,000.00 | 0.00 |
| state_LA | 3 | 9,000.00 | 9,000.00 | 0.00 | 0.00 |
| state_IL | 1 | 5,600.00 | 0.00 | 0.00 | 5,600.00 |
| state_VT | 1 | 4,000.00 | 4,000.00 | 0.00 | 0.00 |
| state_FL | 1 | 3,000.00 | 3,000.00 | 0.00 | 0.00 |
| state_IN | 1 | 1,500.00 | 1,500.00 | 0.00 | 0.00 |
| state_HI | 2 | 1,000.00 | 1,000.00 | 0.00 | 0.00 |
| conduit_self | 1 | 250.00 | 250.00 | 0.00 | 0.00 |

## By cycle
| cycle | gift lines | dollars (net) |
|---|---|---|
| 2007-2008 | 1 | 10,000.00 |
| 2009-2010 | 6 | 38,050.00 |
| 2011-2012 | 23 | 1,215,380.00 |
| 2013-2014 | 49 | 1,757,550.00 |
| 2015-2016 | 48 | 1,030,410.00 |
| 2017-2018 | 117 | 11,887,789.00 |
| 2019-2020 | 252 | 16,388,697.46 |
| 2021-2022 | 268 | 17,534,923.97 |
| 2023-2024 | 256 | 49,098,100.00 |
| 2025-2026 | 71 | 51,975,723.86 |

## Control
A copy of lines.tsv with +1.00 on one line (1901934:1097) sums to 150,936,625.29; A - outside = 150,936,624.29, B - outside = 150,936,624.29: tie FAILS, as it must.

## Rulings applied and points carried
- state_CA David Chiu for City Attorney 2022, 2022-03-11, 500.00, counted twice by both counts: owner ruling round 2 holds the line of filing 2832723 (amendment 1 re-files the period of 2674084) out of the floor (outside_the_floor.tsv, cause POSSIBLE_SECOND_REPORT_SHARED); 2674084:1:581:A stays.
- A state id that differs only by leading zeros under the same name is one recipient (owner ruling round 2): WI:0300054 is written WI:300054 (lines.tsv destination_id_rule names each line changed).
- 2 Massachusetts lines (Lander, Daniel, MA:19588, 2,000.00): blue in B, grey in A; blue here by owner ruling round 3: a party-table row matches by name or by the agency filer id it prints (STATE_CANDIDATE_PARTY.tsv line 57, api.ocpf.us/filer/19588); colour_rule says "by filer id 19588".
- Shapiro for Pennsylvania: PA:name:SHAPIROFORPENNSYLVANIA (2 lines, 550,000.00) and PA:20160016 are one recipient by the normalised name (owner ruling round 3); the floor writes PA:20160016; recipients.tsv names both ids in ids_joined.
- VA 2025-01-07 100,000.00, recipient in no file: destination_id VA:report:436643 (the report id both lines carry); B's id names report 430605. Grey either way.
