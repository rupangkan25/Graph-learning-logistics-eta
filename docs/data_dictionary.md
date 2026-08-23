# Data Dictionary

This is a public orientation document. The authoritative field-level definitions remain in the Phase 2 and Phase 5 feature dictionaries.

| Field | Meaning |
|---|---|
| `trip_uuid` | Source trip identifier used for trip-disjoint splitting and provenance. |
| `source_center` | Origin facility identifier. |
| `destination_center` | Destination facility identifier. |
| `route_type` | Observed route category, including FTL and Carting. |
| `route_schedule_uuid` | Route schedule identifier. |
| `trip_creation_time` | Trip creation timestamp. |
| `od_start_time` | OD-leg start timestamp. |
| `cutoff_timestamp` | Prediction-time cutoff timestamp. |
| `actual_time` | Target cumulative travel time for the canonical OD leg. |
| `osrm_time` | Routing-engine travel-time estimate used as the baseline. |
| `osrm_distance` | Routing-engine distance feature. |
| `is_cutoff` | Cutoff-state indicator. |
| `actual_time / osrm_time` | Diagnostic ratio used in network analysis. |
| `burden_above_proxy_minutes` | `max(actual_time - 1.20 * osrm_time, 0)` in minutes. |

Fields derived from future observations or the target are excluded from prediction features under the Phase 2 leakage contract.
