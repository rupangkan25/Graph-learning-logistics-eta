# Data Dictionary & Assumptions
## Delhivery Graph-Enhanced ETA Intelligence

**Status:** Phase 1 validated; Phase 2 canonical pipeline contract frozen  
**Version:** 1.1  
**Date:** 22 August 2026

## 1. Data Levels

The raw dataset contains route-progress observations. A single `trip_uuid` can contain multiple OD legs, and an OD leg can contain multiple raw observations.

Therefore we distinguish:

### Raw observation level
Individual records in the supplied CSV. These records describe route progress and may repeat the same OD endpoints at different prediction/progress timestamps.

### OD-leg level
The canonical predictive unit. One complete source→destination movement within a `trip_uuid`, identified by:

`trip_uuid + source_center + destination_center + od_start_time + od_end_time`

The Phase 1 audit found **26,369 canonical OD legs**.

### Trip/route level
The broader journey identified by `trip_uuid`. A trip can contain multiple OD legs and must not be used as the default ML observation unit.

### Graph level
Facility nodes and aggregated directed corridors. Graph statistics are calculated from independent canonical OD legs, not raw observations.

A CSV row must not automatically be treated as an independent trip or independent graph observation.

## 2. Important Fields

| Field | Role | Interpretation |
|---|---|---|
| `trip_uuid` | Journey identifier | Can contain multiple OD legs |
| `source_center` | Graph node | Origin facility code |
| `destination_center` | Graph node | Destination facility code |
| `source_name` | Metadata | Human-readable source facility |
| `destination_name` | Metadata | Human-readable destination facility |
| `route_type` | Feature | FTL or Carting |
| `actual_time` | Primary target candidate | Cumulative actual travel time for the OD leg at the observation |
| `segment_actual_time` | Segment metric | Actual time for the local segment/progress interval; not the primary target |
| `osrm_time` | Baseline feature | Cumulative OSRM routing time corresponding to the OD leg |
| `segment_osrm_time` | Segment feature | OSRM time for the local segment |
| `actual_distance_to_destination` | Potential feature | Must be proven available at prediction time before use |
| `osrm_distance` | Baseline feature | OSRM distance |
| `segment_osrm_distance` | Segment feature | Segment OSRM distance |
| `od_start_time` | Temporal feature | OD-leg start timestamp |
| `od_end_time` | Future/end timestamp | End timestamp; unavailable at prediction time |
| `is_cutoff` | Observation-state field | Cutoff/progress indicator |
| `cutoff_factor` | Observation-state field | Cutoff-related value; availability must be frozen before modeling |
| `cutoff_timestamp` | Observation timestamp | Used to identify prediction-time observation where valid |
| `route_schedule_uuid` | Metadata/feature candidate | Schedule grouping |
| `factor` | Derived/leakage field | `actual_time / osrm_time`; must not be used as an ML feature |
| `segment_factor` | Derived/leakage field | Derived from actual segment time; must not be used as an ML feature |
| `start_scan_to_end_scan` | Secondary operational duration | Scan-to-scan elapsed time; not the primary target |

## 3. Canonical OD-Leg Definition

Define:

`OD_leg_id = trip_uuid + source_center + destination_center + od_start_time + od_end_time`

The canonical ML dataset contains one row per OD leg.

The prediction-time observation is selected using the earliest valid observation available for that OD leg. The rule is:

1. Identify the earliest valid `cutoff_timestamp`.
2. If multiple records share that timestamp, prefer the `is_cutoff=True` record where applicable.
3. If no valid cutoff timestamp exists, use a documented fallback based only on information available at prediction time.
4. Validate that the selected observation represents the full cumulative OD-leg travel time.
5. Record how many OD legs required the fallback.

Do not select the canonical row using the target (`actual_time`) itself.

## 4. Core Derived Metrics

### Delay ratio

\[
DelayRatio = rac{ActualTime}{OSRMTime}
\]

Interpretation:
- 1.00 = actual equals OSRM
- 1.20 = actual is 20% above OSRM
- 1.50 = actual is 50% above OSRM

The audit found that approximately **94.8% of canonical OD legs exceed 1.20**, so this threshold is unsuitable as a balanced primary classification target.

### Excess time

\[
ExcessTime = ActualTime - OSRMTime
\]

### High-deviation proxy

\[
HighDeviation = I(DelayRatio > 1.20)
\]

This is an operational proxy, not a contractual SLA breach label, and is secondary/optional because of extreme class imbalance.

## 5. Time Features

Derive, as appropriate:
- hour
- time of day bucket
- day of week
- month/seasonal period
- potentially weekend/weekday

Time buckets must be defined before final evaluation and kept consistent.

## 6. Graph Definition

### Nodes
Unique facility codes from `source_center` and `destination_center`.

Phase 1 confirmed **1,657 unique facilities**.

### Directed edges
Observed source→destination OD-leg movement.

Phase 1 confirmed **2,783 unique directed OD pairs**.

### Edge statistics
Potential statistics:
- independent OD-leg observation count
- median delay ratio
- median excess time
- high-deviation rate
- median distance
- route-type-specific delay
- time-of-day-specific delay

All historical graph statistics used as predictive features must be calculated from independent OD legs in the appropriate training/history window.

Do not count repeated raw observations from the same OD leg as independent edge observations.

## 7. Assumptions

1. Facility codes represent stable network entities during the analyzed period.
2. Historical observations are representative enough to estimate corridor behavior, subject to sampling limitations.
3. OSRM time is an appropriate baseline signal because it is directly supplied in the dataset.
4. Multi-observation OD legs require canonicalization and must not be double-counted.
5. Historical graph features must be generated in a leakage-safe manner.
6. The canonical predictive unit is an OD leg rather than `trip_uuid`.
7. The canonical prediction-time observation must be selected without using target values.

## 8. Critical Limitations

### SLA
No explicit promised-delivery deadline or contractual SLA field is available.

### Revenue
No shipment value/revenue field is available.

### Cost
No transportation-cost field is available for FTL vs Carting.

### Facility capacity
No direct capacity, processing-time target, staffing, or utilization field is available.

### FTL/Carting overlap
Only **23 of 2,783 OD pairs** have observations under both route types. Therefore causal route-type comparisons are not supported.

## 9. Leakage Rules

No feature used for a test observation may be calculated using that observation's target or future information.

### Explicit leakage blacklist
The following are excluded from the predictive feature set unless a later experiment explicitly defines a prediction point at which the field is genuinely available:

- `actual_time`
- `segment_actual_time`
- `factor`
- `segment_factor`
- `start_scan_to_end_scan`
- `od_end_time`
- future `cutoff_timestamp` observations
- future route-progress observations
- post-prediction actual-distance information

Historical corridor and node statistics must be calculated from training/history only.

Node embeddings must be generated without using held-out target information.

## 10. Data Quality Checks Before Modeling

- Missingness
- duplicates and structured duplicate observations
- invalid timestamps
- non-positive durations
- zero/near-zero OSRM times
- actual < 0
- negative segment actual times
- inconsistent cumulative vs segment durations
- duplicate trip/OD-leg observations
- impossible source/destination values
- extreme delay ratios
- prediction-time observation validity
- train/test overlap at trip level
- temporal separation of train/test
- graph-observation independence

Phase 1 findings include:
- 0 exact duplicate rows
- `cutoff_timestamp` contains both second and microsecond precision; all values parse successfully when mixed precision is handled explicitly
- 21 negative `segment_actual_time` values
- structured duplicate timestamp groups requiring canonicalization
- 0 OD legs without a usable cutoff timestamp after mixed-precision parsing

## 11. Phase 2 Modeling Feature Contract

The Phase 2 modeling dataset is generated reproducibly from `canonical_od_legs_phase1.csv`.

### Target

`actual_time`, retained as the prediction target and never used to generate features.

### Allowed features

| Feature family | Fields |
|---|---|
| Routing | `osrm_time`, `osrm_distance` |
| OD and operations | `route_type`, `source_center`, `destination_center`, `route_schedule_uuid`, `is_cutoff` |
| Time | Hour, day of week, month, and weekend indicator derived from `trip_creation_time`, `od_start_time`, and `cutoff_timestamp` |

### Metadata excluded from prediction

`od_leg_id`, `trip_uuid`, `_raw_row_index`, `data`, `split`, and source timestamp columns are retained only for provenance, grouping, and audit.

### Forbidden fields

`actual_time` as a feature, `segment_actual_time`, `factor`, `segment_factor`, `start_scan_to_end_scan`, `od_end_time`, `actual_distance_to_destination`, `segment_osrm_time`, `segment_osrm_distance`, `cutoff_factor`, `delay_ratio`, future observations, and post-prediction information.

No target encoding, historical aggregation, scaling statistic, or other training-derived feature is created in Phase 2. This keeps the Phase 2 dataset free of test-period information; training-derived graph features are deferred to later phases.
