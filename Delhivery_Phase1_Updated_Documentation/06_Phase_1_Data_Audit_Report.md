# Phase 1 — Data Audit Report
## Delhivery Graph-Enhanced ETA Intelligence

**Status:** Completed  
**Audit date:** 22 August 2026  
**Purpose:** Immutable record of the Phase 1 Data Audit before Phase 2 implementation

> This document records the completed Phase 1 audit findings. It is an immutable audit record and is not a replacement for the project specifications. Subsequent specifications incorporate the corrections identified here.

## 1. Executive Verdict

**Phase 1 decision: GO to Phase 2 after specification correction.**

The supplied dataset supports the central research question, but the original data model contained one material structural error: `trip_uuid` is not the canonical predictive unit. A single `trip_uuid` can contain multiple source→destination OD legs.

The canonical modeling unit is therefore an **OD leg**, not `trip_uuid`.

The audit establishes:
- 144,867 raw observations
- 14,817 unique `trip_uuid`s
- 26,369 canonical OD legs
- 1,657 unique facilities
- 2,783 unique directed source→destination OD pairs
- 1,504 route schedules
- a usable trip-disjoint, temporally separated supplied split
- a definable prediction target
- explicit leakage constraints
- a graph construction strategy based on independent OD legs

No ML model was trained during Phase 1.

## 2. Confirmed Dataset Statistics

| Statistic | Confirmed value |
|---|---:|
| Raw observations | 144,867 |
| Unique `trip_uuid` | 14,817 |
| Canonical OD legs | 26,369 |
| Unique facilities | 1,657 |
| Unique directed OD pairs | 2,783 |
| Route schedules | 1,504 |
| FTL raw observations | 99,660 |
| Carting raw observations | 45,207 |
| Training raw observations | 104,858 |
| Test raw observations | 40,009 |
| Exact duplicate rows | 0 |

The previously reported approximate row, trip, facility, and OD statistics were therefore largely confirmed, with the facility count corrected from approximately 1,500 to 1,657.

## 3. Discovered Data Structure

The raw CSV should be understood as a sequence of route-progress observations.

The hierarchy is:

```text
Trip (`trip_uuid`)
   |
   +-- OD leg 1: source → destination
   |      +-- raw observation(s)
   |
   +-- OD leg 2: source → destination
   |      +-- raw observation(s)
   |
   +-- ...
```

A `trip_uuid` can contain multiple OD legs, with a maximum of 8 observed OD legs within one trip.

Therefore:

- `trip_uuid` is a journey identifier.
- An OD leg is the canonical predictive unit.
- Raw observations are not independent graph observations.
- Repeated observations within one OD leg must not be counted independently for graph statistics.

## 4. Canonical OD-Leg Definition

Recommended definition:

`OD_leg_id = trip_uuid + source_center + destination_center + od_start_time + od_end_time`

This produces **26,369 canonical OD legs**.

The canonical data hierarchy is:

```text
Raw observations
       ↓
Canonical OD legs
       ↓
Graph edges / ML dataset
```

The graph contains **1,657 facility nodes** and **2,783 unique directed OD edges**.

## 5. Time-Field Audit

### `actual_time`

`actual_time` behaves as a cumulative actual travel-time measure for the OD leg and is the recommended primary target at the prediction-time canonical observation.

### `segment_actual_time`

`segment_actual_time` represents local segment/progress time and is not the primary OD-leg target.

Audit findings:
- 1,952 zero values
- 21 negative values
- extreme positive values exist and require robust treatment rather than automatic deletion

The 21 negative values are invalid segment observations.

### `osrm_time`

`osrm_time` behaves as the cumulative OSRM estimate corresponding to the OD leg and is the direct OSRM baseline prediction.

### `segment_osrm_time`

`segment_osrm_time` is the local segment-level OSRM estimate and must not be substituted for cumulative OD-leg `osrm_time`.

### Other relevant duration

`start_scan_to_end_scan` represents broader scan-to-scan elapsed time and is not equivalent to `actual_time`. It may be retained for a secondary operational sensitivity analysis but is not recommended as the primary target.

## 6. Prediction-Time Canonical Observation

The modeling dataset must contain one prediction-time record per OD leg.

Recommended selection rule:

1. Identify the earliest valid `cutoff_timestamp`.
2. If multiple observations share that timestamp, prefer the `is_cutoff=True` observation where applicable.
3. For OD legs without a usable cutoff timestamp, apply a documented fallback using only prediction-time information.
4. Validate that the selected observation contains the full cumulative OD-leg target.
5. Store an audit flag for fallback use.

The target must not be used to choose the canonical observation.

Phase 1 found:
- `cutoff_timestamp` values use both second and microsecond precision; the values are not source-missing
- 0 OD legs requiring fallback handling after parsing both timestamp precisions

## 7. Duplicate Audit

There are **0 exact duplicate rows**.

However, there are structured duplicate timestamp observations:
- 3,734 raw rows occur in duplicate `trip_uuid + cutoff_timestamp` groups
- these represent 1,866 duplicate timestamp groups

These are not necessarily accidental duplicates. Some paired records differ in observation-state fields such as `is_cutoff` and segment-level measures.

Therefore generic `drop_duplicates()` must not be used as the canonicalization method.

## 8. Missingness

Core identifiers, target/time fields, distance fields, and core timestamps are complete.

Notable missingness:
- `source_name`: 293
- `destination_name`: 261
- `cutoff_timestamp`: 0 after mixed-precision parsing

Facility codes are complete and should be treated as authoritative graph identifiers.

## 9. Timestamp and Split Audit

Core timestamps parse successfully.

The supplied split is:
- training: 104,858 raw observations
- test: 40,009 raw observations

The split is trip-disjoint and chronologically separated by trip creation time.

This makes the supplied split a viable starting point for Phase 2, subject to validation after canonical OD-leg construction.

## 10. Outlier Audit

Extreme values exist and are not automatically invalid:

| Field | Maximum observed |
|---|---:|
| `actual_time` | 4,532 min |
| `osrm_time` | 1,686 min |
| `segment_actual_time` | 3,051 min |
| `segment_osrm_time` | 1,611 min |
| `start_scan_to_end_scan` | 7,898 min |

The recommendation is to retain valid extremes, use robust metrics, inspect extreme cases, and optionally perform sensitivity analysis rather than deleting or winsorizing observations before understanding them.

## 11. Delay-Ratio Audit

Define:

`DelayRatio = actual_time / osrm_time`

Approximate canonical OD-leg prevalence:
- >1.0: 98.3%
- >1.2: 94.8%
- >1.5: 83.6%
- >2.0: 49.7%
- >3.0: 17.0%
- >5.0: 5.4%
- >10.0: 1.4%

The challenge-defined `DelayRatio > 1.20` proxy is therefore extremely imbalanced.

Recommendation:
- retain it as a descriptive/high-deviation proxy
- downgrade the classifier from a core deliverable to secondary/optional
- do not describe it as a rare delay event

## 12. Leakage Audit

### Explicit leakage blacklist

The following fields are excluded from the predictive feature set unless a future experiment explicitly establishes genuine availability at prediction time:

- `actual_time`
- `segment_actual_time`
- `factor`
- `segment_factor`
- `start_scan_to_end_scan`
- `od_end_time`
- future `cutoff_timestamp` observations
- future route-progress observations
- post-prediction actual-distance information

`factor` is especially important because it is target-derived:

`factor = actual_time / osrm_time`

Likewise, `segment_factor` is target-derived.

Historical corridor/node statistics must be calculated from training/history only.

Node embeddings must not incorporate held-out target information.

## 13. Graph Construction Finding

Graph nodes are facility codes.

Graph edges are directed source→destination OD legs.

The graph must not be built by treating every raw CSV row as an independent edge observation.

Otherwise OD legs with many route-progress observations would be overrepresented.

Recommended aggregation:

```text
Independent historical OD legs
        ↓
source → destination edge
        ↓
median delay ratio / excess time / high-deviation rate / count
```

## 14. FTL vs Carting Audit

The data contains both route types, but overlap is extremely limited.

Only **23 of 2,783 OD pairs** have observations under both FTL and Carting.

Therefore:
- route-type comparisons are observational
- causal claims are not supported
- analyses should be stratified where possible
- no monetary savings should be inferred without cost data

## 15. Target Recommendation

### Primary target

**Cumulative actual OD-leg travel time (`actual_time`) at the canonical prediction-time observation.**

The baseline is:

`PredictedTime = osrm_time`

from the same prediction-time observation.

### Secondary target

`start_scan_to_end_scan` may be investigated as a separate operational elapsed-time target, but should not replace the primary target.

## 16. Confirmed vs Incorrect Assumptions

### Confirmed
- Dataset contains approximately 144,867 rows.
- Approximately 14,817 unique trips.
- 2,783 unique directed OD pairs.
- Multiple observations per journey.
- Multiple route types.
- OSRM and actual-time fields.
- Multi-stage journeys.
- Historical graph construction is feasible.
- Supplied train/test split is trip-disjoint and temporally separated.
- SLA, revenue, cost, capacity, and live traffic limitations remain valid.
- Graph advantage must be experimentally demonstrated.

### Incorrect or requiring correction
- `trip_uuid` is not the canonical modeling unit.
- A raw row is not automatically an independent trip or graph observation.
- Facility count should be recorded as 1,657.
- The trip-level target must not be aggregated directly by `trip_uuid`.
- Graph statistics must be based on independent OD legs.
- `factor` and `segment_factor` are leakage fields.
- The >20% classifier is too imbalanced to be a primary classification deliverable.
- "Delivery time" should be narrowed to cumulative actual OD-leg travel time for the primary research target.

## 17. Required Decisions Before Phase 2

1. Freeze OD leg as the canonical modeling unit.
2. Freeze prediction-time observation selection.
3. Define fallback handling for missing cutoff timestamps.
4. Exclude the explicit leakage blacklist.
5. Treat negative segment times as invalid segment observations.
6. Do not automatically delete structural zero segment values.
7. Build graph statistics from independent OD legs.
8. Treat >20% deviation classification as secondary/optional.
9. Keep `actual_time` as the primary target.
10. Retain `start_scan_to_end_scan` only for optional operational sensitivity analysis.

## 18. Phase 1 GO / NO-GO

### Decision: **GO**

The dataset is sufficiently structured to proceed to Phase 2 once the project specifications are updated with the above corrections.

**Phase 2 should begin with canonical OD-leg pipeline construction and validation.**

## 19. Phase 1 Artifact Validation Addendum

On 22 August 2026, the Phase 1 implementation artifacts were independently validated before Phase 2. The original script had three material reproducibility defects: it referenced `delivery_data(1).csv`, parsed mixed-precision cutoff timestamps with coercion, and used `groupby().first()` for canonicalization. The corrected implementation uses the supplied `delivery_data.csv`, parses timestamps with mixed precision, selects one complete raw observation by stable ordering, and records the selected raw row index.

The corrected result contains 26,369 canonical rows, 0 fallback rows, and every canonical row matches one complete raw observation. The corrected canonical selection differs from the previously generated CSV for 2,855 OD legs; this includes target and OSRM values where the previously invalidated microsecond cutoff caused the wrong observation to be selected.

For Phase 2, the frozen target is `actual_time`. Allowed features are `osrm_time`, `osrm_distance`, `route_type`, `source_center`, `destination_center`, `route_schedule_uuid`, `is_cutoff`, and calendar features derived from prediction-time `trip_creation_time`, `od_start_time`, and `cutoff_timestamp`. `od_leg_id`, `trip_uuid`, `_raw_row_index`, `data`, `split`, and source timestamps are metadata only. Target-derived, post-prediction, actual-distance, segment-level, `cutoff_factor`, `delay_ratio`, and future-observation fields are forbidden.

No model training, GraphSAGE implementation, or dashboard development is part of this decision.
