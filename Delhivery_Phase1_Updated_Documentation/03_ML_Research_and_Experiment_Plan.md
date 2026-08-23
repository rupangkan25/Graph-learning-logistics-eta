# ML Research & Experiment Plan
## Delhivery Graph-Enhanced ETA Intelligence

**Status:** Phase 1 validated; Phase 2 canonical pipeline contract frozen  
**Version:** 1.1  
**Date:** 22 August 2026

## 1. Central Research Question

> **Does logistics-network structure provide incremental predictive information for cumulative actual OD-leg travel time beyond OSRM and conventional OD-leg-level ML?**

This question prevents the project from becoming technology-driven.

## 2. Research Questions

### RQ1
How accurate is OSRM time as a predictor of observed cumulative actual OD-leg travel time?

### RQ2
How much can conventional supervised ML improve upon OSRM?

### RQ3
Do hand-engineered graph/network features provide incremental predictive value?

### RQ4
Do learned graph representations such as node2vec improve performance further?

### RQ5
If GraphSAGE is implemented, does learned message passing outperform simpler graph representations?

### RQ6
Which network conditions are associated with chronic/high deviation from OSRM?

## 3. Hypotheses

### H0
Graph information provides no meaningful incremental improvement over conventional OD-leg-level ML.

### H1
Graph information provides measurable incremental improvement in ETA prediction.

The project will not assume H1 is true.

## 4. Model Ladder

### M0 — OSRM baseline

Prediction:

`PredictedTime = OSRMTime`

Purpose:
Establish how much error exists before learning.

### M1 — Conventional ML

Candidate:
CatBoost or XGBoost.

Inputs:
- OSRM time
- OSRM distance
- route type
- time features
- source/destination
- route schedule
- other leakage-safe prediction-time OD-leg features

Target:
**cumulative actual OD-leg travel time (`actual_time`) at the canonical prediction-time observation.**

### M2 — ML + engineered graph features

Add:
- source/destination degree
- betweenness
- clustering
- historical corridor delay
- historical high-deviation rate
- other justified network statistics

All historical graph features must be generated from independent training/history OD legs only.

### M3 — ML + node2vec

Add learned source/destination node embeddings generated without held-out target leakage.

### M4 — GraphSAGE

Optional advanced model if data preparation, graph formulation, compute, and evaluation support are justified.

## 5. Primary Evaluation Metrics

### MAE

\[
MAE = rac{1}{N}\sum |y_i-\hat y_i|
\]

Lower is better.

### ±15% accuracy

A prediction is counted as accurate if:

\[
rac{|\hat y_i-y_i|}{y_i} \le 0.15
\]

Report the percentage of qualifying OD legs.

## 6. Secondary Metrics

- RMSE
- Median absolute error
- P90/P95 absolute error
- error distribution
- segment-wise performance
- route-type performance
- time-of-day performance
- distance-bucket performance

If a high-deviation classifier is built:
- Precision
- Recall
- F1
- PR-AUC
- ROC-AUC

The classifier is secondary/optional because the audit found `DelayRatio > 1.20` in approximately 94.8% of canonical OD legs.

## 7. Evaluation Protocol

All models must be evaluated on the same held-out OD-leg observations.

The supplied split is:
- trip-disjoint
- chronologically separated by trip creation time

This split should be retained as the starting point, subject to validation during Phase 2 pipeline construction.

A separate validation strategy may be created if needed.

No OD leg may appear in both train and holdout through duplicate or derived records.

## 8. Ablation Strategy

At minimum:

1. OSRM
2. ML without graph
3. ML + graph metrics
4. ML + node2vec

This tells us whether improvements come from:
- machine learning generally,
- graph statistics specifically,
- or learned graph representations.

## 9. Robustness Analysis

Compare model performance by:
- FTL vs Carting
- morning/afternoon/evening/night
- short/medium/long routes
- low/high delay corridors
- low/high centrality facilities
- high/low observation-count corridors

Route-type results must be treated as observational because only 23 of 2,783 OD pairs have both route types.

## 10. What Counts as a Graph Advantage?

A graph advantage must be:
- measured on held-out data,
- consistent across relevant slices,
- materially better than the strongest non-graph baseline,
- not explained by leakage or simply adding duplicate route identifiers.

A small numerical improvement will not automatically be called a meaningful advantage.

## 11. Error Analysis

For the strongest model:
- inspect largest underpredictions
- inspect largest overpredictions
- identify systematic corridor failures
- identify facility-level patterns
- compare model errors to OSRM errors

The goal is to understand why the model improves or fails.

## 12. Expected ML Deliverable

A final comparison table:

| Model | MAE | ±15% Accuracy | Relative MAE Improvement |
|---|---:|---:|---:|
| OSRM | To be measured | To be measured | — |
| Conventional ML | To be measured | To be measured | To be measured |
| ML + Graph | To be measured | To be measured | To be measured |
| GraphSAGE | Optional | Optional | Optional |

No result will be fabricated before execution.

## 10. Phase 2 Input Contract

The modeling dataset will use `actual_time` as the target. Its allowed features are `osrm_time`, `osrm_distance`, `route_type`, `source_center`, `destination_center`, `route_schedule_uuid`, `is_cutoff`, and calendar features derived from prediction-time `trip_creation_time`, `od_start_time`, and `cutoff_timestamp`.

`od_leg_id`, `trip_uuid`, `_raw_row_index`, `data`, `split`, and source timestamps are metadata only. Target-derived fields, post-prediction fields, segment actual fields, `cutoff_factor`, actual distance-to-destination, and all future observations are forbidden.

The supplied test split remains the final holdout. Validation is the latest 20% of training trips by `trip_creation_time`; training is the earlier 80%. No target encoding or other train-fitted transformation is introduced before the OSRM baseline.
