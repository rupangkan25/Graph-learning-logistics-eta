# Phase 4 Conventional ML Report

## Evaluation Contract

- Dataset: frozen Phase 2 canonical OD-leg modeling dataset.
- Target: `actual_time`.
- Predictive inputs: frozen Phase 2 feature set only.
- Training rows: `split == train` only.
- Validation rows: `split == validation` only.
- Test rows: `split == test` only and evaluated once after model selection.
- No graph features, historical aggregates, target encoding, or forbidden fields were used.

## Model Selection

CatBoost candidates were trained on the training split and compared by validation MAE.

| Candidate | Validation MAE | Validation RMSE | Within ±15% |
|---|---:|---:|---:|
| catboost_depth6 | 38.9580 | 79.6512 | 39.124% |
| catboost_depth8 | 37.7937 | 76.9038 | 41.023% |
| catboost_depth10 | 38.3300 | 78.1693 | 40.998% |

Selected candidate: `catboost_depth8`.

## Test Metrics

| Metric | OSRM | CatBoost | Absolute improvement | Percentage improvement |
|---|---:|---:|---:|---:|
| MAE | 107.7577 | 42.2770 | 65.4808 | 60.77% |
| RMSE | 248.1440 | 100.9028 | 147.2412 | 59.34% |
| Median absolute error | 39.0000 | 19.3290 | 19.6710 | 50.44% |
| P90 absolute error | 217.0000 | 90.0026 | 126.9974 | 58.52% |
| P95 absolute error | 494.0000 | 138.1753 | 355.8247 | 72.03% |
| Within ±15% | 0.0438 | 0.3660 | 0.3222 | 735.69% |

## Residual Analysis

- Mean residual (`actual_time - prediction`): -2.87 minutes.
- Median residual: -8.61 minutes.
- Underprediction rate: 34.35%.
- P95 absolute residual: 138.18 minutes.
- Maximum absolute residual: 2355.68 minutes.

## Error Analysis

### Route type

| Group | N | MAE | RMSE | Median AE | P95 AE | Within ±15% | Underprediction |
|---|---:|---:|---:|---:|---:|---:|---:|
| Carting | 3810 | 33.13 | 85.89 | 16.88 | 100.08 | 29.58% | 35.28% |
| FTL | 3611 | 51.93 | 114.63 | 23.17 | 184.16 | 44.00% | 33.37% |

### Time of day

| Group | N | MAE | RMSE | Median AE | P95 AE | Within ±15% | Underprediction |
|---|---:|---:|---:|---:|---:|---:|---:|
| Night | 3582 | 35.32 | 77.28 | 17.60 | 117.80 | 36.77% | 35.04% |
| Morning | 1434 | 57.72 | 129.39 | 27.59 | 181.36 | 32.29% | 32.08% |
| Afternoon | 826 | 65.09 | 165.17 | 25.23 | 231.58 | 38.50% | 34.02% |
| Evening | 1579 | 32.11 | 69.48 | 17.11 | 107.77 | 39.14% | 35.02% |

### OSRM distance bucket

| Group | N | MAE | RMSE | Median AE | P95 AE | Within ±15% | Underprediction |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0-50 | 4471 | 27.56 | 71.15 | 14.27 | 81.77 | 30.42% | 35.14% |
| 50-100 | 1629 | 50.65 | 126.97 | 23.95 | 139.08 | 36.28% | 34.38% |
| 100-250 | 769 | 64.65 | 102.21 | 43.06 | 198.33 | 44.60% | 33.03% |
| 250-500 | 249 | 76.28 | 156.93 | 52.54 | 192.66 | 64.26% | 27.31% |
| 500-1000 | 129 | 110.89 | 192.46 | 60.00 | 331.46 | 78.29% | 36.43% |
| 1000+ | 174 | 143.73 | 210.61 | 107.65 | 370.35 | 92.53% | 28.16% |

### Source, destination, and OD-pair slices

Only groups with at least 30 test OD legs are included.
The ten highest-MAE eligible groups are:

| Type | Group | N | MAE | RMSE | Within ±15% | Underprediction |
|---|---|---:|---:|---:|---:|---:|
| destination_center | `IND712311AAA` | 57 | 246.44 | 365.98 | 43.86% | 52.63% |
| destination_center | `IND209304AAA` | 61 | 92.52 | 151.61 | 60.66% | 47.54% |
| destination_center | `IND110037AAM` | 56 | 83.03 | 116.14 | 46.43% | 41.07% |
| destination_center | `IND842001AAA` | 51 | 75.15 | 103.17 | 56.86% | 43.14% |
| destination_center | `IND562132AAA` | 153 | 73.85 | 156.78 | 41.83% | 29.41% |
| destination_center | `IND501359AAE` | 98 | 73.23 | 118.95 | 37.76% | 19.39% |
| source_center | `IND000000ACB` | 286 | 72.19 | 150.16 | 63.64% | 30.07% |
| destination_center | `IND462022AAA` | 54 | 69.54 | 97.00 | 53.70% | 37.04% |
| source_center | `IND712311AAA` | 50 | 68.40 | 109.37 | 68.00% | 54.00% |
| destination_center | `IND160002AAC` | 109 | 68.25 | 118.57 | 44.04% | 30.28% |

## Feature Importance

CatBoost importance is reported as the model's prediction-value-change importance.

| Feature | Importance |
|---|---:|
| `osrm_time` | 35.6608 |
| `osrm_distance` | 29.4532 |
| `destination_center` | 9.3644 |
| `route_schedule_uuid` | 5.8198 |
| `cutoff_timestamp_hour` | 5.0449 |
| `source_center` | 4.7372 |
| `trip_creation_hour` | 3.6621 |
| `od_start_hour` | 2.7607 |
| `trip_creation_dayofweek` | 0.9367 |
| `route_type` | 0.7190 |

## Interpretation

- CatBoost test MAE is 42.28 minutes versus OSRM MAE of 107.76 minutes.
- CatBoost reduces MAE by 65.48 minutes (60.77%).
- CatBoost is within ±15% for 36.60% of test OD legs.
- Feature importance is predictive association, not causal evidence.
- Route-type comparisons remain observational because same-OD overlap is limited.

## Phase 5 Gate

GO to Phase 5 — Graph Construction. Conventional ML establishes the non-graph benchmark required for measuring incremental graph value.
