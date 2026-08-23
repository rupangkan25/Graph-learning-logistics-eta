# Phase 7 GraphSAGE Evaluation Report

## Evaluation Contract

- Frozen Phase 2 train/validation/test split.
- Target: `actual_time`.
- Graph: Phase 5 training-history directed graph only.
- Node features: training-graph in-degree, out-degree, betweenness, and clustering coefficient.
- Edge representation: directed `source_center -> destination_center`.
- Message passing: two layers with separate incoming and outgoing mean aggregation.
- OD-leg representation: source embedding, destination embedding, absolute difference, and elementwise product.
- Edge inputs: full frozen Phase 5 all-graph feature set.
- Unseen facilities: zero node features and an inductive default representation.
- Candidate selection: validation MAE only; test set evaluated after selection.
- No validation/test targets or future observations enter graph construction or node features.

## Test-Set Comparison

| Model | MAE | RMSE | Median AE | P90 AE | P95 AE | ±15% |
|---|---:|---:|---:|---:|---:|---:|
| catboost_baseline | 42.2770 | 100.9028 | 19.3290 | 90.0026 | 138.1753 | 36.599% |
| catboost_all_graph | 37.2344 | 93.2430 | 16.7825 | 74.8491 | 128.1060 | 40.830% |
| catboost_node2vec_validation_selected | 36.8036 | 92.3518 | 16.9876 | 71.1106 | 124.9602 | 41.100% |
| graphsage | 35.8545 | 98.1925 | 12.9955 | 72.6611 | 131.6731 | 48.201% |

## GraphSAGE Incremental Results

- Versus CatBoost MAE: 6.4224 minutes (15.19%).
- Versus engineered graph MAE: 1.3799 minutes (3.71%).
- Versus validation-selected Node2Vec MAE: 0.9490 minutes (2.58%).

## Complexity and Coverage

- Selected candidate: `graphsage_hidden32`.
- Trainable parameters: 55849.
- Training time: 54.65 seconds.
- Test inference time: 0.0085 seconds.
- Test source embedding coverage: 97.615%.
- Test destination embedding coverage: 97.426%.

## Decision

GraphSAGE improves the frozen test MAE over both engineered graph features and validation-selected Node2Vec.
It also improves median absolute error and ±15% accuracy, but Node2Vec remains better on RMSE, P90, and P95 absolute error.
Recommendation: use GraphSAGE as the accuracy-oriented candidate when average/typical error is the primary objective; retain Node2Vec as the simpler tail-robust candidate when worst-case error and lower representation complexity are more important.
The GraphSAGE gain over Node2Vec is measurable but modest: 0.9490 minutes of MAE, or 2.58%.
