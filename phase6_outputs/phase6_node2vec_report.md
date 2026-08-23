# Phase 6 Node2Vec Evaluation Report

## Evaluation Contract

- Dataset: frozen Phase 5 canonical OD-leg graph-feature dataset.
- Target: `actual_time`.
- Split: unchanged Phase 2 train/validation/test split.
- Node2Vec graph: training-history graph only (`split == train`).
- Node2Vec training uses directed random walks and skip-gram negative sampling.
- No validation/test targets or future observations update the graph or embeddings.
- Node embeddings are appended to the strongest Phase 5 feature set.

- Split counts: train=14999, validation=3949, test=7421.
- Main embedding dimension: 32.
- Embedding graph nodes: 1539.
- Generated skip-gram pairs: 552774.

## Frozen Test-Set Comparison

| Model | MAE | RMSE | Median AE | P90 AE | P95 AE | ±15% |
|---|---:|---:|---:|---:|---:|---:|
| catboost_baseline | 42.2770 | 100.9028 | 19.3290 | 90.0026 | 138.1753 | 36.599% |
| catboost_structural_graph | 39.2661 | 95.1458 | 17.7389 | 81.4562 | 129.2566 | 38.768% |
| catboost_corridor_history | 37.8913 | 94.6002 | 16.8426 | 76.8521 | 129.1109 | 40.897% |
| catboost_all_graph | 37.2344 | 93.2430 | 16.7825 | 74.8491 | 128.1060 | 40.830% |
| catboost_node2vec | 36.8036 | 92.3518 | 16.9876 | 71.1106 | 124.9602 | 41.100% |

## Improvements

- Node2Vec versus frozen CatBoost MAE: 5.4734 minutes (12.95%).
- Node2Vec versus best Phase 5 all-graph MAE: 0.4309 minutes (1.16%).

## Dimension Sensitivity

| Dimension | MAE | RMSE | Median AE | P90 AE | P95 AE | ±15% |
|---:|---:|---:|---:|---:|---:|---:|
| 32 | 36.8036 | 92.3518 | 16.9876 | 71.1106 | 124.9602 | 41.100% |
| 16 | 36.3112 | 90.1114 | 16.6032 | 71.9515 | 126.5957 | 41.490% |
| 64 | 36.2306 | 90.6804 | 16.6471 | 73.0070 | 123.2585 | 41.854% |

## Decision

Node2Vec test MAE is 36.8036 minutes; best Phase 5 all-graph test MAE is 37.2344 minutes.
Node2Vec improves MAE versus frozen CatBoost by 5.4734 minutes (12.95%) and improves over the best Phase 5 model by 0.4309 minutes (1.16%).
Conclusion: learned graph representation adds a small but measurable incremental signal beyond engineered graph features.
Dimension selection must use validation only: 16 dimensions had the best validation MAE; the 64-dimensional test result is reported as sensitivity, not as a test-selected model.
Phase 7 gate: GO to GraphSAGE, subject to the same frozen split and leakage controls.
