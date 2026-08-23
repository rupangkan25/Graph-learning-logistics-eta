# Phase 3 OSRM Baseline Report

## Evaluation Contract

- Dataset: frozen Phase 2 canonical OD-leg modeling dataset.
- Evaluation split: `split == test` only.
- Prediction: `osrm_time`.
- Target: `actual_time`.
- No model training, graph feature, historical aggregate, or test-derived training statistic was used.
- Test rows: 7421.

## Overall Test Metrics

| Metric | Value |
|---|---:|
| MAE | 107.7577 |
| RMSE | 248.1440 |
| Median absolute error | 39.0000 |
| P90 absolute error | 217.0000 |
| P95 absolute error | 494.0000 |
| Within ±15% of actual | 4.379% |

## Actual / OSRM Ratio Distribution

| Statistic | Value |
|---|---:|
| P25 | 1.6429 |
| Median | 2.0000 |
| Mean | 2.6171 |
| P75 | 2.6275 |
| P90 | 3.9000 |
| P95 | 5.5357 |
| P99 | 14.6539 |
| P99.9 | 33.9262 |
| Maximum | 57.9130 |

## Error Analysis

### Route type

| Group | N | MAE | RMSE | Median AE | P95 AE | Within ±15% |
|---|---:|---:|---:|---:|---:|---:|
| Carting | 3810 | 55.67 | 121.75 | 31.00 | 153.00 | 4.67% |
| FTL | 3611 | 162.71 | 333.02 | 54.00 | 815.00 | 4.07% |

### Time of day

| Group | N | MAE | RMSE | Median AE | P95 AE | Within ±15% |
|---|---:|---:|---:|---:|---:|---:|
| Night | 3582 | 89.30 | 213.50 | 35.00 | 356.85 | 4.47% |
| Morning | 1434 | 125.64 | 255.30 | 52.00 | 525.35 | 3.14% |
| Afternoon | 826 | 164.71 | 342.92 | 63.00 | 824.25 | 1.69% |
| Evening | 1579 | 103.60 | 255.50 | 34.00 | 486.00 | 6.71% |

### OSRM distance bucket

| Group | N | MAE | RMSE | Median AE | P95 AE | Within ±15% |
|---|---:|---:|---:|---:|---:|---:|
| 0-50 | 4471 | 44.19 | 100.89 | 26.00 | 120.00 | 5.19% |
| 50-100 | 1629 | 87.25 | 175.37 | 53.00 | 226.60 | 5.03% |
| 100-250 | 769 | 158.21 | 211.00 | 112.00 | 471.20 | 1.43% |
| 250-500 | 249 | 255.43 | 302.08 | 224.00 | 458.20 | 0.00% |
| 500-1000 | 129 | 594.39 | 667.55 | 528.00 | 1307.00 | 0.00% |
| 1000+ | 174 | 1138.09 | 1191.20 | 1082.50 | 1924.75 | 0.00% |

### Source, destination, and OD-pair slices

Only groups with at least 30 test OD legs are included.
The following are the ten highest-MAE eligible groups:

| Type | Group | N | MAE | RMSE | Within ±15% |
|---|---|---:|---:|---:|---:|
| destination_center | `IND712311AAA` | 57 | 770.25 | 930.37 | 0.00% |
| destination_center | `IND110037AAM` | 56 | 463.25 | 733.87 | 0.00% |
| source_center | `IND000000ACB` | 286 | 423.78 | 647.19 | 3.50% |
| destination_center | `IND842001AAA` | 51 | 412.63 | 478.21 | 0.00% |
| source_center | `IND712311AAA` | 50 | 369.16 | 655.75 | 0.00% |
| destination_center | `IND562132AAA` | 153 | 358.08 | 637.49 | 2.61% |
| destination_center | `IND462022AAA` | 54 | 352.89 | 476.16 | 0.00% |
| destination_center | `IND209304AAA` | 61 | 324.41 | 370.89 | 0.00% |
| destination_center | `IND000000ACB` | 234 | 287.39 | 448.53 | 2.14% |
| source_center | `IND462022AAA` | 49 | 284.37 | 366.28 | 0.00% |

## Interpretation

- The baseline has MAE 107.76 minutes and RMSE 248.14 minutes on the held-out test set.
- The median absolute error is 39.00 minutes, while the P95 is 494.00 minutes.
- OSRM is within ±15% of actual for 4.38% of test OD legs.
- The median actual/OSRM ratio is 2.000; the mean is 2.617.
- The baseline gap is substantial enough to justify testing conventional ML, subject to error-slice and leakage controls.
- A notable asymmetry is expected where actual/OSRM ratios are materially above 1.0: OSRM systematically underestimates observed travel time.

## Phase 4 Gate

GO to Phase 4 — Conventional ML. The OSRM baseline establishes a non-trivial held-out error gap, and the frozen modeling dataset is available for controlled comparison.
