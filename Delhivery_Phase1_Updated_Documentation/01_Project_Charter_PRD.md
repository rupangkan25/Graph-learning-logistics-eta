# Delhivery Graph-Enhanced ETA Intelligence
## Project Charter / PRD

**Status:** Phase 1 validated; Phase 2 canonical pipeline contract frozen  
**Version:** 1.1  
**Date:** 22 August 2026

## 1. Executive Summary

Delhivery's logistics network is a multi-hop system in which shipments move between facilities through interconnected corridors. The supplied dataset contains historical route-progress observations associated with OD legs, with both OSRM estimates and observed actual travel-time fields.

The project will investigate whether historical operational behavior and logistics-network structure can improve delivery-time prediction beyond an OSRM-only baseline and conventional OD-leg-level machine learning.

The central hypothesis is:

> **Does the structure and historical behavior of Delhivery's logistics network contain incremental predictive information that improves cumulative actual OD-leg travel-time prediction beyond OSRM and conventional trip-level ML?**

The graph will also be used to identify structurally important and chronically delayed hubs/corridors and translate those findings into operational recommendations.

## 2. Problem Statement

OSRM provides a road-routing estimate for a route. However, the observed cumulative actual OD-leg travel time can deviate from that estimate because of operational factors such as facility handling, recurring corridor behavior, route type, time-of-day effects, and network-level bottlenecks.

We therefore model:

**Actual OD-leg travel time = OSRM estimate + systematic operational/network effects + residual variation**

The goal is to learn and explain the systematic component.

## 3. Value Proposition

The project aims to help operations teams:

1. Produce more reliable ETAs.
2. Identify hubs whose structural position makes their delays disproportionately important.
3. Identify corridors with chronic actual-vs-OSRM underestimation.
4. Support FTL vs Carting decisions using historical evidence.
5. Estimate the potential impact of targeted network interventions.

## 4. Primary User

**Head of Network Operations / Network Planning team**

Secondary users:
- ETA/product analytics teams
- transportation planning teams
- facility operations teams

## 5. Core Use Cases

### UC1 — ETA prediction
Given a shipment/OD leg and its attributes available at prediction time, predict cumulative actual travel time.

### UC2 — High-deviation identification
Estimate whether an OD leg is likely to exceed the challenge-defined 20% actual-vs-OSRM deviation threshold. This is a secondary analysis only because the audit found the class to be extremely imbalanced.

### UC3 — Bottleneck identification
Rank facilities and corridors by structural importance and delay exposure.

### UC4 — Route-type decision support
Analyze when FTL vs Carting is associated with better reliability, subject to strong data limitations.

### UC5 — Intervention prioritization
Estimate the potential effect of improving high-impact hubs/corridors.

## 6. Scope

### Must Have
- Data validation and canonical raw-observation → OD-leg pipeline
- Directed logistics graph
- Corridor delay statistics
- Bottleneck analysis
- OSRM-only baseline
- Conventional ML ETA model
- Graph-enhanced ML model
- MAE and ±15% accuracy comparison
- Top-5 bottleneck analysis
- Strategy recommendations
- Explicit limitations and reproducible methodology

### Should Have
- Node2vec representation
- Graph-derived structural features
- High-deviation classification as a secondary/optional analysis
- Segment/time-of-day/route-type performance breakdowns
- Intervention simulation

### Nice to Have
- GraphSAGE
- Streamlit dashboard
- Interactive network visualization

## 7. Non-Goals

- Rebuilding OSRM or replacing a routing engine.
- Claiming that OSRM is inherently inaccurate in all contexts.
- Producing contractual SLA breach labels when no SLA deadline is supplied.
- Claiming actual revenue-at-risk without shipment-value/revenue data.
- Claiming actual FTL/Carting monetary savings without cost data.
- Building a production-grade real-time dispatch system.

## 8. Dataset Baseline

Supplied file: `delivery_data.csv`

Phase 1 audit confirmed:
- **144,867 raw observations**
- **24 raw columns**
- **14,817 unique `trip_uuid`s**
- **26,369 canonical OD legs**
- **1,657 unique facility codes**
- **2,783 unique directed source→destination OD pairs**
- **1,504 route schedules**
- Multi-leg `trip_uuid`s are present.
- Route types include FTL and Carting.
- OSRM and actual-time fields are present.
- Timestamp fields allow time-of-day features.
- The supplied train/test split is trip-disjoint and chronologically separated by trip creation time.
- `cutoff_timestamp` uses mixed second/microsecond precision; all raw values parse successfully with mixed-precision parsing.
- No OD leg requires fallback after correct timestamp parsing.

Important fields include:
`trip_uuid`, `source_center`, `destination_center`, `source_name`, `destination_name`, `route_type`, `actual_time`, `segment_actual_time`, `osrm_time`, `segment_osrm_time`, `actual_distance_to_destination`, `osrm_distance`, `segment_osrm_distance`, `od_start_time`, `od_end_time`, `is_cutoff`, `cutoff_factor`, `cutoff_timestamp`.

### Canonical data hierarchy

```text
Raw observations
      ↓
Canonical OD legs
      ↓
Graph edges / ML dataset
```

A `trip_uuid` can contain multiple OD legs and therefore is not the canonical modeling unit.

## 9. Success Criteria

The project succeeds if it can:

1. Establish a credible OSRM-only baseline.
2. Establish a strong conventional ML baseline.
3. Test whether graph information provides incremental predictive value.
4. Evaluate all models on the same leakage-safe holdout.
5. Report MAE and percentage within ±15% of actual.
6. Produce reproducible bottleneck rankings.
7. Translate findings into operational recommendations without unsupported claims.

No minimum improvement percentage will be invented in advance. The graph advantage must be measured.

## 10. Known Data Gaps

| Missing information | Treatment |
|---|---|
| Contractual SLA deadline | Use >20% actual-vs-OSRM deviation only as a clearly labelled proxy |
| Shipment revenue/value | Do not claim observed revenue-at-risk; use shipment impact or scenario analysis |
| FTL/Carting monetary cost | Do not claim actual cost savings without external cost inputs |
| Facility capacity | Do not infer physical capacity as fact |
| Direct live traffic state | Use historical behavior; do not equate it with live traffic |

Additional audited limitations:
- Only **23 of 2,783 OD pairs** have observations under both FTL and Carting; route-type comparisons are therefore observational and highly confounded.
- The >20% deviation label is extremely imbalanced and should not be treated as a primary classification objective.

## 11. Core Project Narrative

We are not building a graph because graphs are inherently better than OSRM.

We are testing whether:

> **network structure + historical logistics behavior provide predictive information that OSRM and conventional trip-level ML do not capture.**

The graph is therefore both a predictive representation and an operational intelligence layer.

For the predictive experiment, the canonical observation is an OD leg and its prediction-time cumulative `actual_time`. The graph is constructed from independent historical OD legs rather than repeated raw route-progress observations.

## 12. Phase 2 Modeling Contract

### Target

`actual_time` from the validated prediction-time canonical observation.

### Allowed prediction-time features

- `osrm_time`
- `osrm_distance`
- `route_type`
- `source_center`
- `destination_center`
- `route_schedule_uuid`
- `is_cutoff`
- Calendar features derived from `trip_creation_time`, `od_start_time`, and `cutoff_timestamp`: hour, day of week, month, and weekend indicator.

### Retained metadata, not features

`od_leg_id`, `trip_uuid`, `_raw_row_index`, `data`, `split`, and the original timestamp fields are retained for provenance, grouping, and audit only.

### Forbidden fields

`actual_time` as an input, `segment_actual_time`, `factor`, `segment_factor`, `start_scan_to_end_scan`, `od_end_time`, `actual_distance_to_destination`, `segment_osrm_time`, `segment_osrm_distance`, `cutoff_factor`, `delay_ratio`, future observations, and any target-derived or post-prediction field.
