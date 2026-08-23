# Phase 2 Pipeline Validation Report

## Contract

- Target: `actual_time`.
- Allowed predictive features: `osrm_time`, `osrm_distance`, `route_type`, `source_center`, `destination_center`, `route_schedule_uuid`, `is_cutoff`, `trip_creation_hour`, `trip_creation_dayofweek`, `trip_creation_month`, `trip_creation_is_weekend`, `od_start_hour`, `od_start_dayofweek`, `od_start_month`, `od_start_is_weekend`, `cutoff_timestamp_hour`, `cutoff_timestamp_dayofweek`, `cutoff_timestamp_month`, `cutoff_timestamp_is_weekend`.
- No target encoding, scaling, historical aggregation, or graph feature is generated.
- The supplied test period is not used to calculate any feature or split statistic.
- Validation uses the latest 2131 training trips by `trip_creation_time`.

## Validation Checks

- PASS: input_rows_equal_modeling_rows
- PASS: one_row_per_od_leg
- PASS: raw_index_preserved_and_unique
- PASS: target_non_null
- PASS: allowed_features_non_null
- PASS: all_temporal_sources_parseable
- PASS: forbidden_fields_absent_from_modeling_columns
- PASS: raw_index_not_a_predictive_feature
- PASS: target_not_a_predictive_feature
- PASS: no_train_validation_trip_overlap
- PASS: no_train_test_trip_overlap
- PASS: no_validation_test_trip_overlap
- PASS: chronological_train_validation_test_order
- PASS: no_training_derived_features
- PASS: validation_is_latest_20_percent_training_trips

## Leakage Audit

- Forbidden columns present in modeling dataset: none.
- `_raw_row_index` is retained as provenance and excluded from predictive features.
- `actual_time` is retained only as the target.
- All generated features are direct prediction-time fields or deterministic calendar transforms.

## Split Overlap

- `train_validation_trip_overlap`: 0
- `train_test_trip_overlap`: 0
- `validation_test_trip_overlap`: 0

## Feature Availability

- Generated feature columns: 19.
- Missing generated feature values: 0.
- Parseable timestamp sources: True.

## Decision

Pipeline validation: PASS.
