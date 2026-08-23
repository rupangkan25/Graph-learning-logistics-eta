# Phase 5 Logistics Graph and Graph-Feature Report

## Graph Construction

- Full canonical graph nodes: 1657.
- Full canonical directed edges: 2783.
- Training-history graph nodes: 1539.
- Training-history directed edges: 2388.
- Full graph weakly connected components: 64.
- Full graph strongly connected components: 545.
- Full graph isolated nodes: 0.
- Full graph density: 0.00101422.
- Structural predictive features use the training-history graph only.
- Corridor historical features use only earlier training OD legs ordered by `cutoff_timestamp`.
- Validation and test targets never update corridor histories.

## Ablation Results on Frozen Test Set

| Model | MAE | RMSE | Median AE | P90 AE | P95 AE | ±15% |
|---|---:|---:|---:|---:|---:|---:|
| catboost_baseline | 42.2770 | 100.9028 | 19.3290 | 90.0026 | 138.1753 | 36.599% |
| catboost_structural_graph | 39.2661 | 95.1458 | 17.7389 | 81.4562 | 129.2566 | 38.768% |
| catboost_corridor_history | 37.8913 | 94.6002 | 16.8426 | 76.8521 | 129.1109 | 40.897% |
| catboost_all_graph | 37.2344 | 93.2430 | 16.7825 | 74.8491 | 128.1060 | 40.830% |

The baseline row is the frozen Phase 4 CatBoost model. Graph models use the same CatBoost hyperparameters and unchanged splits.

## Incremental Comparison

| Model | Metric | Value | Improvement vs CatBoost | Percentage |
|---|---|---:|---:|---:|
| catboost_structural_graph | mae | 39.2661 | 3.0109 | 7.12% |
| catboost_structural_graph | rmse | 95.1458 | 5.7570 | 5.71% |
| catboost_structural_graph | median_absolute_error | 17.7389 | 1.5901 | 8.23% |
| catboost_structural_graph | p90_absolute_error | 81.4562 | 8.5465 | 9.50% |
| catboost_structural_graph | p95_absolute_error | 129.2566 | 8.9187 | 6.45% |
| catboost_structural_graph | within_15_percent | 0.3877 | 0.0217 | 5.93% |
| catboost_corridor_history | mae | 37.8913 | 4.3857 | 10.37% |
| catboost_corridor_history | rmse | 94.6002 | 6.3026 | 6.25% |
| catboost_corridor_history | median_absolute_error | 16.8426 | 2.4863 | 12.86% |
| catboost_corridor_history | p90_absolute_error | 76.8521 | 13.1505 | 14.61% |
| catboost_corridor_history | p95_absolute_error | 129.1109 | 9.0645 | 6.56% |
| catboost_corridor_history | within_15_percent | 0.4090 | 0.0430 | 11.75% |
| catboost_all_graph | mae | 37.2344 | 5.0425 | 11.93% |
| catboost_all_graph | rmse | 93.2430 | 7.6598 | 7.59% |
| catboost_all_graph | median_absolute_error | 16.7825 | 2.5465 | 13.17% |
| catboost_all_graph | p90_absolute_error | 74.8491 | 15.1535 | 16.84% |
| catboost_all_graph | p95_absolute_error | 128.1060 | 10.0693 | 7.29% |
| catboost_all_graph | within_15_percent | 0.4083 | 0.0423 | 11.56% |

## Error Analysis

### Route type

| Model | Group | N | MAE | RMSE | P95 AE | ±15% | Underprediction |
|---|---|---:|---:|---:|---:|---:|---:|
| catboost_baseline | Carting | 3810 | 33.13 | 85.89 | 100.08 | 29.58% | 35.28% |
| catboost_baseline | FTL | 3611 | 51.93 | 114.63 | 184.16 | 44.00% | 33.37% |
| catboost_structural_graph | Carting | 3810 | 30.78 | 81.20 | 88.32 | 31.13% | 34.04% |
| catboost_structural_graph | FTL | 3611 | 48.22 | 107.92 | 179.19 | 46.83% | 34.01% |
| catboost_corridor_history | Carting | 3810 | 28.84 | 74.72 | 84.05 | 31.92% | 31.89% |
| catboost_corridor_history | FTL | 3611 | 47.44 | 111.81 | 180.53 | 50.37% | 33.40% |
| catboost_all_graph | Carting | 3810 | 29.19 | 75.37 | 83.04 | 31.08% | 33.73% |
| catboost_all_graph | FTL | 3611 | 45.73 | 108.97 | 166.83 | 51.12% | 33.65% |

### Time of day

| Model | Group | N | MAE | RMSE | P95 AE | ±15% | Underprediction |
|---|---|---:|---:|---:|---:|---:|---:|
| catboost_baseline | Night | 3582 | 35.32 | 77.28 | 117.80 | 36.77% | 35.04% |
| catboost_baseline | Morning | 1434 | 57.72 | 129.39 | 181.36 | 32.29% | 32.08% |
| catboost_baseline | Afternoon | 826 | 65.09 | 165.17 | 231.58 | 38.50% | 34.02% |
| catboost_baseline | Evening | 1579 | 32.11 | 69.48 | 107.77 | 39.14% | 35.02% |
| catboost_structural_graph | Night | 3582 | 32.48 | 71.96 | 109.63 | 39.50% | 36.26% |
| catboost_structural_graph | Morning | 1434 | 52.57 | 119.22 | 173.68 | 34.94% | 31.45% |
| catboost_structural_graph | Afternoon | 826 | 62.32 | 160.14 | 229.05 | 43.83% | 33.41% |
| catboost_structural_graph | Evening | 1579 | 30.51 | 66.92 | 95.07 | 37.94% | 31.60% |
| catboost_corridor_history | Night | 3582 | 31.76 | 74.10 | 110.80 | 41.93% | 33.31% |
| catboost_corridor_history | Morning | 1434 | 48.63 | 110.67 | 155.46 | 35.29% | 30.13% |
| catboost_corridor_history | Afternoon | 826 | 61.14 | 161.45 | 225.66 | 41.53% | 35.96% |
| catboost_corridor_history | Evening | 1579 | 29.89 | 69.60 | 95.00 | 43.32% | 31.60% |
| catboost_all_graph | Night | 3582 | 30.69 | 72.36 | 105.68 | 43.41% | 36.24% |
| catboost_all_graph | Morning | 1434 | 47.88 | 109.04 | 156.32 | 33.89% | 31.45% |
| catboost_all_graph | Afternoon | 826 | 59.53 | 160.36 | 206.62 | 42.25% | 35.59% |
| catboost_all_graph | Evening | 1579 | 30.74 | 68.79 | 107.35 | 40.53% | 28.94% |

### OSRM distance bucket

| Model | Group | N | MAE | RMSE | P95 AE | ±15% | Underprediction |
|---|---|---:|---:|---:|---:|---:|---:|
| catboost_baseline | 0-50 | 4471 | 27.56 | 71.15 | 81.77 | 30.42% | 35.14% |
| catboost_baseline | 50-100 | 1629 | 50.65 | 126.97 | 139.08 | 36.28% | 34.38% |
| catboost_baseline | 100-250 | 769 | 64.65 | 102.21 | 198.33 | 44.60% | 33.03% |
| catboost_baseline | 250-500 | 249 | 76.28 | 156.93 | 192.66 | 64.26% | 27.31% |
| catboost_baseline | 500-1000 | 129 | 110.89 | 192.46 | 331.46 | 78.29% | 36.43% |
| catboost_baseline | 1000+ | 174 | 143.73 | 210.61 | 370.35 | 92.53% | 28.16% |
| catboost_structural_graph | 0-50 | 4471 | 25.79 | 66.51 | 75.93 | 31.89% | 34.51% |
| catboost_structural_graph | 50-100 | 1629 | 44.77 | 115.13 | 116.67 | 39.35% | 32.47% |
| catboost_structural_graph | 100-250 | 769 | 62.21 | 99.32 | 212.21 | 47.33% | 34.07% |
| catboost_structural_graph | 250-500 | 249 | 70.80 | 153.32 | 185.66 | 69.48% | 29.72% |
| catboost_structural_graph | 500-1000 | 129 | 96.16 | 175.70 | 287.31 | 86.82% | 41.86% |
| catboost_structural_graph | 1000+ | 174 | 145.22 | 219.57 | 399.38 | 92.53% | 36.21% |
| catboost_corridor_history | 0-50 | 4471 | 24.13 | 60.48 | 70.53 | 33.46% | 32.32% |
| catboost_corridor_history | 50-100 | 1629 | 41.89 | 114.70 | 112.25 | 43.89% | 33.15% |
| catboost_corridor_history | 100-250 | 769 | 56.17 | 96.82 | 176.40 | 52.80% | 33.42% |
| catboost_corridor_history | 250-500 | 249 | 77.07 | 153.34 | 189.73 | 61.04% | 29.72% |
| catboost_corridor_history | 500-1000 | 129 | 114.99 | 215.55 | 410.60 | 84.50% | 39.53% |
| catboost_corridor_history | 1000+ | 174 | 160.12 | 234.51 | 427.72 | 90.23% | 31.03% |
| catboost_all_graph | 0-50 | 4471 | 24.03 | 60.60 | 66.31 | 32.21% | 33.10% |
| catboost_all_graph | 50-100 | 1629 | 41.05 | 113.65 | 107.03 | 45.79% | 35.05% |
| catboost_all_graph | 100-250 | 769 | 54.91 | 94.95 | 187.71 | 55.92% | 34.98% |
| catboost_all_graph | 250-500 | 249 | 75.57 | 150.76 | 170.07 | 57.43% | 26.51% |
| catboost_all_graph | 500-1000 | 129 | 109.27 | 203.31 | 399.83 | 84.50% | 37.98% |
| catboost_all_graph | 1000+ | 174 | 154.33 | 229.11 | 435.57 | 93.10% | 37.36% |

### Source, destination, and OD-pair slices

Eligible groups have at least 30 test OD legs. The ten highest-MAE groups for the all-graph model are:

| Type | Group | N | MAE | RMSE | ±15% |
|---|---|---:|---:|---:|---:|
| destination_center | `IND712311AAA` | 57 | 270.09 | 395.29 | 42.11% |
| source_center | `IND712311AAA` | 50 | 84.42 | 138.69 | 66.00% |
| destination_center | `IND842001AAA` | 51 | 81.52 | 124.13 | 60.78% |
| source_center | `IND000000ACB` | 286 | 77.72 | 153.95 | 59.79% |
| destination_center | `IND501359AAE` | 98 | 74.08 | 123.12 | 37.76% |
| source_center | `IND110037AAM` | 71 | 72.71 | 193.60 | 29.58% |
| destination_center | `IND462022AAA` | 54 | 71.13 | 95.74 | 48.15% |
| destination_center | `IND421302AAG` | 169 | 70.29 | 128.08 | 28.99% |
| destination_center | `IND209304AAA` | 61 | 68.08 | 108.11 | 68.85% |
| destination_center | `IND562132AAA` | 153 | 67.27 | 150.86 | 41.18% |

## Feature Importance

Top all-graph CatBoost features by prediction-value-change importance:

| Feature | Importance |
|---|---:|
| `osrm_time` | 36.6864 |
| `osrm_distance` | 24.7634 |
| `hist_corridor_median_actual_time` | 14.3453 |
| `hist_corridor_median_excess_time` | 10.0951 |
| `hist_corridor_median_delay_ratio` | 1.3157 |
| `cutoff_timestamp_hour` | 1.2809 |
| `graph_destination_betweenness` | 1.2619 |
| `graph_destination_out_degree` | 0.9622 |
| `od_start_hour` | 0.8641 |
| `graph_destination_clustering` | 0.8580 |
| `graph_source_clustering` | 0.8297 |
| `graph_destination_in_degree` | 0.8001 |
| `trip_creation_hour` | 0.7545 |
| `hist_corridor_count` | 0.6027 |
| `graph_source_betweenness` | 0.5038 |

## Decision

Best all-graph test MAE: 37.2344 minutes.
CatBoost baseline test MAE: 42.2770 minutes.
A graph advantage is claimed only if the all-graph model improves the frozen CatBoost benchmark on the held-out test set.
