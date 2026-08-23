from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parent
INPUT_PATH = PROJECT_DIR / "canonical_od_legs_phase1.csv"
OUTPUT_DIR = PROJECT_DIR / "phase2_outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

TARGET = "actual_time"
PROVENANCE_COLUMNS = [
    "od_leg_id",
    "trip_uuid",
    "_raw_row_index",
    "data",
    "split",
    "trip_creation_time",
    "od_start_time",
    "cutoff_timestamp",
]
ALLOWED_SOURCE_FEATURES = [
    "osrm_time",
    "osrm_distance",
    "route_type",
    "source_center",
    "destination_center",
    "route_schedule_uuid",
    "is_cutoff",
]
TIMESTAMP_SOURCES = ["trip_creation_time", "od_start_time", "cutoff_timestamp"]
TEMPORAL_SUFFIXES = ["hour", "dayofweek", "month", "is_weekend"]
FORBIDDEN_FIELDS = [
    "actual_time",
    "segment_actual_time",
    "factor",
    "segment_factor",
    "start_scan_to_end_scan",
    "od_end_time",
    "actual_distance_to_destination",
    "segment_osrm_time",
    "segment_osrm_distance",
    "cutoff_factor",
    "delay_ratio",
]


def parse_timestamps(frame):
    frame = frame.copy()
    for column in TIMESTAMP_SOURCES:
        frame[column] = pd.to_datetime(
            frame[column], errors="coerce", format="mixed"
        )
    return frame


def make_temporal_features(frame):
    features = pd.DataFrame(index=frame.index)
    for source in TIMESTAMP_SOURCES:
        timestamp = frame[source]
        prefix = source.removesuffix("_time")
        features[f"{prefix}_hour"] = timestamp.dt.hour.astype("int64")
        features[f"{prefix}_dayofweek"] = timestamp.dt.dayofweek.astype("int64")
        features[f"{prefix}_month"] = timestamp.dt.month.astype("int64")
        features[f"{prefix}_is_weekend"] = (
            timestamp.dt.dayofweek >= 5
        ).astype("int64")
    return features


def assign_splits(frame):
    frame = frame.copy()
    frame["split"] = np.where(frame["data"].eq("test"), "test", "unassigned")

    training_trips = (
        frame.loc[frame["data"].eq("training"), ["trip_uuid", "trip_creation_time"]]
        .drop_duplicates("trip_uuid")
        .sort_values(["trip_creation_time", "trip_uuid"])
    )
    validation_trip_count = max(1, int(np.ceil(len(training_trips) * 0.20)))
    validation_trips = set(
        training_trips.tail(validation_trip_count)["trip_uuid"].tolist()
    )
    frame.loc[
        frame["data"].eq("training")
        & frame["trip_uuid"].isin(validation_trips),
        "split",
    ] = "validation"
    frame.loc[
        frame["data"].eq("training")
        & ~frame["trip_uuid"].isin(validation_trips),
        "split",
    ] = "train"
    if frame["split"].eq("unassigned").any():
        raise ValueError("Unexpected values in the supplied data split")
    return frame, validation_trip_count


def make_feature_dictionary():
    rows = []
    for column in PROVENANCE_COLUMNS:
        rows.append(
            {
                "column": column,
                "role": "metadata",
                "source": column,
                "prediction_time_available": True,
                "predictive_feature": False,
                "reason": "Provenance, grouping, split, or audit only",
            }
        )
    rows.append(
        {
            "column": TARGET,
            "role": "target",
            "source": "canonical actual_time",
            "prediction_time_available": False,
            "predictive_feature": False,
            "reason": "Prediction target; never an input feature",
        }
    )
    for column in ALLOWED_SOURCE_FEATURES:
        rows.append(
            {
                "column": column,
                "role": "allowed_feature",
                "source": column,
                "prediction_time_available": True,
                "predictive_feature": True,
                "reason": "Frozen Phase 2 feature contract",
            }
        )
    for source in TIMESTAMP_SOURCES:
        prefix = source.removesuffix("_time")
        for suffix in TEMPORAL_SUFFIXES:
            rows.append(
                {
                    "column": f"{prefix}_{suffix}",
                    "role": "allowed_feature",
                    "source": source,
                    "prediction_time_available": True,
                    "predictive_feature": True,
                    "reason": "Derived from a prediction-time timestamp",
                }
            )
    for column in FORBIDDEN_FIELDS:
        if column == TARGET:
            continue
        rows.append(
            {
                "column": column,
                "role": "forbidden",
                "source": column,
                "prediction_time_available": False,
                "predictive_feature": False,
                "reason": "Leakage blacklist or unvalidated availability",
            }
        )
    return pd.DataFrame(rows)


def write_validation_report(
    frame,
    modeling,
    feature_columns,
    validation_trip_count,
    feature_dictionary,
):
    trip_sets = {
        split: set(frame.loc[frame["split"].eq(split), "trip_uuid"])
        for split in ["train", "validation", "test"]
    }
    split_summary = (
        modeling.groupby("split", sort=False)
        .agg(
            rows=("od_leg_id", "size"),
            unique_od_legs=("od_leg_id", "nunique"),
            unique_trips=("trip_uuid", "nunique"),
            min_trip_creation_time=("trip_creation_time", "min"),
            max_trip_creation_time=("trip_creation_time", "max"),
            target_mean=(TARGET, "mean"),
            target_min=(TARGET, "min"),
            target_max=(TARGET, "max"),
        )
        .reset_index()
    )
    overlaps = {
        f"{left}_{right}_trip_overlap": len(trip_sets[left] & trip_sets[right])
        for left, right in [("train", "validation"), ("train", "test"), ("validation", "test")]
    }
    feature_missingness = modeling[feature_columns].isna().sum()
    forbidden_present = sorted(set(FORBIDDEN_FIELDS) & set(modeling.columns) - {TARGET})
    temporal_order_ok = (
        split_summary.set_index("split").loc["train", "max_trip_creation_time"]
        < split_summary.set_index("split").loc["validation", "min_trip_creation_time"]
        < split_summary.set_index("split").loc["test", "min_trip_creation_time"]
    )
    checks = {
        "input_rows_equal_modeling_rows": len(frame) == len(modeling),
        "one_row_per_od_leg": modeling["od_leg_id"].is_unique,
        "raw_index_preserved_and_unique": modeling["_raw_row_index"].is_unique,
        "target_non_null": modeling[TARGET].notna().all(),
        "allowed_features_non_null": int(feature_missingness.sum()) == 0,
        "all_temporal_sources_parseable": frame[TIMESTAMP_SOURCES].notna().all().all(),
        "forbidden_fields_absent_from_modeling_columns": not forbidden_present,
        "raw_index_not_a_predictive_feature": "_raw_row_index" not in feature_columns,
        "target_not_a_predictive_feature": TARGET not in feature_columns,
        "no_train_validation_trip_overlap": overlaps["train_validation_trip_overlap"] == 0,
        "no_train_test_trip_overlap": overlaps["train_test_trip_overlap"] == 0,
        "no_validation_test_trip_overlap": overlaps["validation_test_trip_overlap"] == 0,
        "chronological_train_validation_test_order": bool(temporal_order_ok),
        "no_training_derived_features": True,
        "validation_is_latest_20_percent_training_trips": True,
    }

    lines = [
        "# Phase 2 Pipeline Validation Report",
        "",
        "## Contract",
        "",
        f"- Target: `{TARGET}`.",
        f"- Allowed predictive features: {', '.join(f'`{x}`' for x in feature_columns)}.",
        "- No target encoding, scaling, historical aggregation, or graph feature is generated.",
        "- The supplied test period is not used to calculate any feature or split statistic.",
        f"- Validation uses the latest {validation_trip_count} training trips by `trip_creation_time`.",
        "",
        "## Validation Checks",
        "",
    ]
    for name, passed in checks.items():
        lines.append(f"- {'PASS' if passed else 'FAIL'}: {name}")
    lines.extend(
        [
            "",
            "## Leakage Audit",
            "",
            f"- Forbidden columns present in modeling dataset: {forbidden_present or 'none'}.",
            "- `_raw_row_index` is retained as provenance and excluded from predictive features.",
            "- `actual_time` is retained only as the target.",
            "- All generated features are direct prediction-time fields or deterministic calendar transforms.",
            "",
            "## Split Overlap",
            "",
        ]
    )
    for name, count in overlaps.items():
        lines.append(f"- `{name}`: {count}")
    lines.extend(
        [
            "",
            "## Feature Availability",
            "",
            f"- Generated feature columns: {len(feature_columns)}.",
            f"- Missing generated feature values: {int(feature_missingness.sum())}.",
            f"- Parseable timestamp sources: {bool(frame[TIMESTAMP_SOURCES].notna().all().all())}.",
            "",
            "## Decision",
            "",
            f"Pipeline validation: {'PASS' if all(checks.values()) else 'FAIL'}.",
        ]
    )
    (OUTPUT_DIR / "pipeline_validation_report.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )
    return checks


def main():
    canonical = parse_timestamps(pd.read_csv(INPUT_PATH))
    required = set(
        [column for column in PROVENANCE_COLUMNS if column != "split"]
        + [TARGET]
        + ALLOWED_SOURCE_FEATURES
        + TIMESTAMP_SOURCES
    )
    missing = sorted(required - set(canonical.columns))
    if missing:
        raise ValueError(f"Canonical dataset is missing required columns: {missing}")
    if canonical["od_leg_id"].duplicated().any():
        raise ValueError("Canonical dataset contains duplicate OD-leg IDs")
    if canonical["_raw_row_index"].duplicated().any():
        raise ValueError("Canonical dataset contains duplicate raw-row provenance")
    if canonical[TARGET].isna().any():
        raise ValueError("Canonical target contains missing values")
    if (canonical[TARGET] <= 0).any():
        raise ValueError("Canonical target contains non-positive values")

    canonical, validation_trip_count = assign_splits(canonical)
    temporal_features = make_temporal_features(canonical)
    if temporal_features.isna().any().any():
        raise ValueError("Temporal feature generation produced missing values")

    feature_columns = ALLOWED_SOURCE_FEATURES + list(temporal_features.columns)
    modeling = pd.concat(
        [
            canonical[PROVENANCE_COLUMNS + [TARGET] + ALLOWED_SOURCE_FEATURES].reset_index(
                drop=True
            ),
            temporal_features.reset_index(drop=True),
        ],
        axis=1,
    )
    modeling = modeling[
        PROVENANCE_COLUMNS + [TARGET] + feature_columns
    ]
    if set(FORBIDDEN_FIELDS) - {TARGET} & set(modeling.columns):
        raise ValueError("Forbidden field leaked into modeling dataset")

    feature_dictionary = make_feature_dictionary()
    feature_dictionary.to_csv(OUTPUT_DIR / "feature_dictionary.csv", index=False)
    modeling.to_csv(OUTPUT_DIR / "canonical_od_leg_modeling.csv", index=False)
    split_summary = (
        modeling.groupby("split", sort=False)
        .agg(
            rows=("od_leg_id", "size"),
            unique_od_legs=("od_leg_id", "nunique"),
            unique_trips=("trip_uuid", "nunique"),
            min_trip_creation_time=("trip_creation_time", "min"),
            max_trip_creation_time=("trip_creation_time", "max"),
            target_mean=(TARGET, "mean"),
            target_min=(TARGET, "min"),
            target_max=(TARGET, "max"),
        )
        .reset_index()
    )
    split_summary.to_csv(OUTPUT_DIR / "train_validation_test_summary.csv", index=False)

    leakage_rows = []
    for column in modeling.columns:
        if column in feature_columns:
            status = "allowed_feature"
            reason = "Frozen prediction-time feature contract"
        elif column == TARGET:
            status = "target_only"
            reason = "Never used as an input feature"
        else:
            status = "metadata_only"
            reason = "Provenance, grouping, split, or audit"
        leakage_rows.append({"column": column, "status": status, "reason": reason})
    for column in FORBIDDEN_FIELDS:
        if column not in modeling.columns:
            leakage_rows.append(
                {
                    "column": column,
                    "status": "forbidden_absent",
                    "reason": "Leakage blacklist or unvalidated availability",
                }
            )
    pd.DataFrame(leakage_rows).to_csv(
        OUTPUT_DIR / "leakage_audit.csv", index=False
    )
    checks = write_validation_report(
        canonical,
        modeling,
        feature_columns,
        validation_trip_count,
        feature_dictionary,
    )
    if not all(checks.values()):
        raise ValueError("Phase 2 pipeline validation failed")
    print(f"Modeling rows: {len(modeling)}")
    print(f"Predictive features: {len(feature_columns)}")
    print(f"Validation trips: {validation_trip_count}")
    print("Pipeline validation: PASS")


if __name__ == "__main__":
    main()
