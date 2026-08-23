# Technical Design Document
## Delhivery Graph-Enhanced ETA Intelligence

**Status:** Phase 1 validated; Phase 2 canonical pipeline contract frozen  
**Version:** 1.1  
**Date:** 22 August 2026

## 1. Architecture Overview

```text
Raw CSV
  |
  v
Data Validation
  |
  v
Raw Observation Dataset
  |
  v
Canonical OD-Leg Dataset
  |                 |
  |                 +----------------+
  v                                  |
Directed Graph                        |
  |                                  |
  v                                  v
Graph Features                 Prediction-Time ML Dataset
  |                                  |
  +----------------+-----------------+
                   |
                   v
          Traditional ML / Graph ML
                   |
                   v
             Model Benchmark
              +-----------+
              |           |
              v           v
         ETA Results  Network Intelligence
                          |
                          v
                    Operations Strategy
```

## 2. Data Processing Layers

### Layer A — Raw
Original `delivery_data.csv`. Immutable input.

### Layer B — Validated
Cleaned and validated observations with documented exclusions.

### Layer C — OD-Leg
One canonical record per OD leg. Phase 1 confirmed **26,369 OD legs**.

### Layer D — Graph
Facility nodes and directed corridor edges. Edge statistics are calculated from independent canonical OD legs.

### Layer E — ML
One prediction-time canonical record per OD leg, with target `actual_time` and only prediction-time-safe features.

The broader `trip_uuid` remains available as a journey identifier but is not the default modeling unit.

## 3. Canonical OD-Leg Construction

Define:

`OD_leg_id = trip_uuid + source_center + destination_center + od_start_time + od_end_time`

A single `trip_uuid` may contain multiple OD legs.

### Prediction-time observation selection

1. Group raw observations into OD legs.
2. Identify the earliest valid `cutoff_timestamp`.
3. If multiple observations share that timestamp, prefer the `is_cutoff=True` record where applicable.
4. If no valid cutoff timestamp exists, apply a documented fallback based only on prediction-time information.
5. Validate that the selected observation carries the full cumulative OD-leg `actual_time`.
6. Store an audit flag indicating whether fallback was required.

The canonical observation must never be selected by maximizing or otherwise inspecting the target.

## 4. Graph Construction

### Nodes
Unique facility codes from source and destination columns.

Phase 1 confirmed **1,657 nodes**.

### Edges
Directed source→destination movement at the OD-leg level.

Phase 1 confirmed **2,783 unique directed OD pairs**.

### Edge weight
Primary candidate:
median historical `actual_time / osrm_time` for independent OD legs in the training/history window.

Alternative edge attributes:
- count of independent OD legs
- median excess time
- high-deviation rate
- route-type-specific statistics
- time-of-day-specific statistics

### Stratification
Maintain route-type and time-of-day statistics rather than collapsing all operating conditions into one number.

**Important:** repeated raw route-progress observations from one OD leg must not be counted as independent graph observations.

## 5. Bottleneck Analytics

Calculate:
- in-degree
- out-degree
- betweenness centrality
- clustering coefficient

Combine with operational statistics:
- OD-leg volume
- median delay ratio
- high-deviation rate
- affected volume

A final bottleneck score will be defined transparently before ranking.

## 6. ETA Target

Primary target:

**cumulative actual OD-leg travel time (`actual_time`) at the canonical prediction-time observation.**

Secondary/optional target:

**`start_scan_to_end_scan`** for operational elapsed-time sensitivity analysis.

Secondary classification proxy:

`DelayRatio > 1.20`

This classifier is not a primary deliverable because Phase 1 found extreme class imbalance.

## 7. Baseline Feature Families

### Routing
- OSRM time
- OSRM distance
- other routing-derived information demonstrably available at prediction time

### OD-Leg
- route type
- source
- destination
- route schedule

### Temporal
- hour
- time-of-day bucket
- day of week
- month/season

### Operational
- cutoff-related fields only where their availability at prediction time is established

### Explicitly excluded
- actual target fields
- target-derived factors
- future timestamps/observations
- post-prediction actual movement information

## 8. Graph Feature Families

### Structural
- degree
- betweenness
- clustering

### Corridor behavior
- historical median delay ratio
- high-deviation rate
- independent OD-leg observation count

### Learned representations
- node2vec embeddings
- optional GraphSAGE embeddings

All historical graph features must be calculated using training/history information only.

## 9. Leakage Prevention

This is a first-class design requirement.

For a held-out observation:
- historical corridor features must not include its target,
- historical node statistics must not use future target information,
- embeddings must be generated in a way consistent with the evaluation split,
- target aggregation must not accidentally use future segments unavailable at prediction time,
- canonical row selection must not inspect target values.

### Leakage blacklist

Exclude:
- `actual_time`
- `segment_actual_time`
- `factor`
- `segment_factor`
- `start_scan_to_end_scan`
- `od_end_time`
- future `cutoff_timestamp` observations
- future route-progress fields
- post-prediction actual-distance information

## 8.1 Phase 2 Modeling Dataset Contract

The first modeling dataset contains one row per validated canonical OD leg.

Target:
`actual_time`.

Allowed prediction-time features:
`osrm_time`, `osrm_distance`, `route_type`, `source_center`, `destination_center`, `route_schedule_uuid`, `is_cutoff`, plus hour, day-of-week, month, and weekend features derived from `trip_creation_time`, `od_start_time`, and `cutoff_timestamp`.

Metadata retained but excluded from features:
`od_leg_id`, `trip_uuid`, `_raw_row_index`, `data`, `split`, and source timestamp fields.

Forbidden in Phase 2:
all target-derived fields, `segment_actual_time`, `factor`, `segment_factor`, `start_scan_to_end_scan`, `od_end_time`, `actual_distance_to_destination`, `segment_osrm_time`, `segment_osrm_distance`, `cutoff_factor`, `delay_ratio`, and future observations.

No train-fitted target aggregation or graph feature is created in this phase.

## 10. Model Candidates

### Primary tabular model
CatBoost or XGBoost.

Selection criteria:
- validation performance
- categorical handling
- interpretability
- reproducibility
- training efficiency

### Graph representation
Start with node2vec.

GraphSAGE is an optional second-stage model if the graph formulation and evaluation support it.

## 11. Explainability

For the tabular model:
- feature importance
- SHAP where appropriate
- partial dependence/conditional analysis where useful

For graph analysis:
- centrality
- corridor delay
- neighborhood characteristics

Avoid claiming that model feature importance proves causality.

## 12. FTL vs Carting

Treat route-type selection as a decision-support analysis.

Because only 23 of 2,783 OD pairs have both route types and no direct cost field:
- do not make causal claims,
- report observed differences,
- stratify by time/distance/source/network context,
- use scenario analysis only when assumptions are explicit.

## 13. Intervention Simulation

Potential interventions:
- parallel/alternative corridor
- facility improvement
- route-type shift

Impact estimation should use historical data/model-based scenarios and clearly distinguish:
- observed facts
- model estimates
- assumptions.

## 14. Reproducibility

Record:
- Python version
- package versions
- random seeds
- data version/hash
- train/validation/test split
- model hyperparameters
- feature-generation configuration
- canonical OD-leg construction configuration
- prediction-time observation selection rule
- leakage blacklist/version

## 15. Proposed Repository Structure

```text
delhivery-graph-eta/
├── data/
├── docs/
├── notebooks/
│   ├── 01_data_audit.ipynb
│   ├── 02_od_leg_pipeline.ipynb
│   ├── 03_graph_construction.ipynb
│   ├── 04_osrm_baseline.ipynb
│   ├── 05_ml_baseline.ipynb
│   ├── 06_graph_features.ipynb
│   ├── 07_graph_ml.ipynb
│   ├── 08_ftl_carting.ipynb
│   └── 09_intervention_analysis.ipynb
├── src/
├── configs/
├── reports/
└── README.md
```
