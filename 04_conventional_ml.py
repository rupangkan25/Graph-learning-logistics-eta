import json
from pathlib import Path

import numpy as np
import pandas as pd
from catboost import CatBoostRegressor


PROJECT_DIR = Path(__file__).resolve().parent
INPUT_PATH = PROJECT_DIR / "phase2_outputs" / "canonical_od_leg_modeling.csv"
FEATURE_DICTIONARY_PATH = (
    PROJECT_DIR / "phase2_outputs" / "feature_dictionary.csv"
)
OSRM_METRICS_PATH = PROJECT_DIR / "phase3_outputs" / "osrm_baseline_metrics.json"
OUTPUT_DIR = PROJECT_DIR / "phase4_outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

TARGET = "actual_time"
MIN_GROUP_SIZE = 30
SEED = 42
CAT_FEATURES = [
    "route_type",
    "source_center",
    "destination_center",
    "route_schedule_uuid",
    "is_cutoff",
]
TIME_OF_DAY_ORDER = ["Night", "Morning", "Afternoon", "Evening"]
DISTANCE_BUCKET_ORDER = [
    "0-50",
    "50-100",
    "100-250",
    "250-500",
    "500-1000",
    "1000+",
]


def metric_values(actual, prediction):
    absolute_error = np.abs(actual - prediction)
    relative_error = absolute_error / actual
    return {
        "n": int(len(actual)),
        "mae": float(np.mean(absolute_error)),
        "rmse": float(np.sqrt(np.mean((actual - prediction) ** 2))),
        "median_absolute_error": float(np.median(absolute_error)),
        "p90_absolute_error": float(np.percentile(absolute_error, 90)),
        "p95_absolute_error": float(np.percentile(absolute_error, 95)),
        "within_15_percent": float(np.mean(relative_error <= 0.15)),
        "mean_actual_time": float(np.mean(actual)),
        "mean_prediction": float(np.mean(prediction)),
    }


def frame_metrics(frame, prediction_column):
    return metric_values(
        frame[TARGET].to_numpy(dtype=float),
        frame[prediction_column].to_numpy(dtype=float),
    )


def prepare_features(frame, feature_columns):
    result = frame[feature_columns].copy()
    for column in CAT_FEATURES:
        result[column] = result[column].astype(str)
    return result


def add_analysis_columns(frame):
    frame = frame.copy()
    frame["time_of_day"] = pd.cut(
        frame["od_start_hour"],
        bins=[-1, 5, 11, 17, 23],
        labels=TIME_OF_DAY_ORDER,
    )
    frame["distance_bucket"] = pd.cut(
        frame["osrm_distance"],
        bins=[-np.inf, 50, 100, 250, 500, 1000, np.inf],
        labels=DISTANCE_BUCKET_ORDER,
        right=False,
    )
    frame["absolute_error"] = (frame[TARGET] - frame["prediction"]).abs()
    frame["residual_actual_minus_prediction"] = (
        frame[TARGET] - frame["prediction"]
    )
    frame["relative_error"] = frame["absolute_error"] / frame[TARGET]
    return frame


def grouped_metrics(frame, group_type, group_column, ordered_values=None):
    rows = []
    for group_value, group in frame.groupby(
        group_column, observed=False, dropna=False
    ):
        if len(group) < MIN_GROUP_SIZE:
            continue
        result = frame_metrics(group, "prediction")
        residual = group["residual_actual_minus_prediction"]
        result.update(
            {
                "group_type": group_type,
                "group": str(group_value),
                "mean_residual_actual_minus_prediction": float(residual.mean()),
                "underprediction_rate": float((residual > 0).mean()),
            }
        )
        rows.append(result)
    result = pd.DataFrame(rows)
    if result.empty:
        return result
    if ordered_values is not None:
        order = {value: index for index, value in enumerate(ordered_values)}
        result["_order"] = result["group"].map(order).fillna(len(order))
        result = result.sort_values(["_order", "group"]).drop(columns="_order")
    return result


def source_destination_metrics(frame):
    rows = []
    for group_type, column in [
        ("source_center", "source_center"),
        ("destination_center", "destination_center"),
        ("od_pair", "od_pair"),
    ]:
        for group_value, group in frame.groupby(column, dropna=False):
            if len(group) < MIN_GROUP_SIZE:
                continue
            result = frame_metrics(group, "prediction")
            residual = group["residual_actual_minus_prediction"]
            result.update(
                {
                    "group_type": group_type,
                    "group": str(group_value),
                    "mean_residual_actual_minus_prediction": float(residual.mean()),
                    "underprediction_rate": float((residual > 0).mean()),
                }
            )
            rows.append(result)
    return pd.DataFrame(rows)


def write_report(
    selected_params,
    validation_results,
    test_metrics,
    osrm_metrics,
    comparison,
    ratio_summary,
    analyses,
    residual_summary,
    feature_importance,
):
    lines = [
        "# Phase 4 Conventional ML Report",
        "",
        "## Evaluation Contract",
        "",
        "- Dataset: frozen Phase 2 canonical OD-leg modeling dataset.",
        "- Target: `actual_time`.",
        "- Predictive inputs: frozen Phase 2 feature set only.",
        "- Training rows: `split == train` only.",
        "- Validation rows: `split == validation` only.",
        "- Test rows: `split == test` only and evaluated once after model selection.",
        "- No graph features, historical aggregates, target encoding, or forbidden fields were used.",
        "",
        "## Model Selection",
        "",
        "CatBoost candidates were trained on the training split and compared by validation MAE.",
        "",
        "| Candidate | Validation MAE | Validation RMSE | Within ±15% |",
        "|---|---:|---:|---:|",
    ]
    for name, result in validation_results.items():
        lines.append(
            f"| {name} | {result['mae']:.4f} | {result['rmse']:.4f} | "
            f"{result['within_15_percent']:.3%} |"
        )
    lines.extend(
        [
            "",
            f"Selected candidate: `{selected_params['candidate']}`.",
            "",
            "## Test Metrics",
            "",
            "| Metric | OSRM | CatBoost | Absolute improvement | Percentage improvement |",
            "|---|---:|---:|---:|---:|",
        ]
    )
    for key, label in [
        ("mae", "MAE"),
        ("rmse", "RMSE"),
        ("median_absolute_error", "Median absolute error"),
        ("p90_absolute_error", "P90 absolute error"),
        ("p95_absolute_error", "P95 absolute error"),
        ("within_15_percent", "Within ±15%"),
    ]:
        row = comparison.loc[comparison["metric"].eq(key)].iloc[0]
        lines.append(
            f"| {label} | {row['osrm']:.4f} | {row['catboost']:.4f} | "
            f"{row['absolute_improvement']:.4f} | {row['percentage_improvement']:.2%} |"
        )
    lines.extend(
        [
            "",
            "## Residual Analysis",
            "",
            f"- Mean residual (`actual_time - prediction`): {residual_summary['mean']:.2f} minutes.",
            f"- Median residual: {residual_summary['median']:.2f} minutes.",
            f"- Underprediction rate: {residual_summary['underprediction_rate']:.2%}.",
            f"- P95 absolute residual: {residual_summary['p95_absolute_error']:.2f} minutes.",
            f"- Maximum absolute residual: {residual_summary['max_absolute_error']:.2f} minutes.",
            "",
            "## Error Analysis",
            "",
        ]
    )
    for title, key in [
        ("Route type", "route_type"),
        ("Time of day", "time_of_day"),
        ("OSRM distance bucket", "distance_bucket"),
    ]:
        lines.extend(
            [
                f"### {title}",
                "",
                "| Group | N | MAE | RMSE | Median AE | P95 AE | Within ±15% | Underprediction |",
                "|---|---:|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for _, row in analyses[key].iterrows():
            lines.append(
                f"| {row['group']} | {int(row['n'])} | {row['mae']:.2f} | "
                f"{row['rmse']:.2f} | {row['median_absolute_error']:.2f} | "
                f"{row['p95_absolute_error']:.2f} | {row['within_15_percent']:.2%} | "
                f"{row['underprediction_rate']:.2%} |"
            )
        lines.append("")

    eligible = analyses["source_destination"].copy()
    worst = eligible.sort_values(["mae", "n"], ascending=[False, False]).head(10)
    lines.extend(
        [
            "### Source, destination, and OD-pair slices",
            "",
            f"Only groups with at least {MIN_GROUP_SIZE} test OD legs are included.",
            "The ten highest-MAE eligible groups are:",
            "",
            "| Type | Group | N | MAE | RMSE | Within ±15% | Underprediction |",
            "|---|---|---:|---:|---:|---:|---:|",
        ]
    )
    for _, row in worst.iterrows():
        lines.append(
            f"| {row['group_type']} | `{row['group']}` | {int(row['n'])} | "
            f"{row['mae']:.2f} | {row['rmse']:.2f} | {row['within_15_percent']:.2%} | "
            f"{row['underprediction_rate']:.2%} |"
        )
    lines.extend(
        [
            "",
            "## Feature Importance",
            "",
            "CatBoost importance is reported as the model's prediction-value-change importance.",
            "",
            "| Feature | Importance |",
            "|---|---:|",
        ]
    )
    for _, row in feature_importance.head(10).iterrows():
        lines.append(f"| `{row['feature']}` | {row['importance']:.4f} |")
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            f"- CatBoost test MAE is {test_metrics['mae']:.2f} minutes versus OSRM MAE of {osrm_metrics['mae']:.2f} minutes.",
            f"- CatBoost reduces MAE by {comparison.loc[comparison['metric'].eq('mae'), 'absolute_improvement'].iloc[0]:.2f} minutes "
            f"({comparison.loc[comparison['metric'].eq('mae'), 'percentage_improvement'].iloc[0]:.2%}).",
            f"- CatBoost is within ±15% for {test_metrics['within_15_percent']:.2%} of test OD legs.",
            "- Feature importance is predictive association, not causal evidence.",
            "- Route-type comparisons remain observational because same-OD overlap is limited.",
            "",
            "## Phase 5 Gate",
            "",
            "GO to Phase 5 — Graph Construction. Conventional ML establishes the non-graph benchmark required for measuring incremental graph value.",
        ]
    )
    (OUTPUT_DIR / "phase4_conventional_ml_report.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def main():
    frame = pd.read_csv(INPUT_PATH)
    feature_dictionary = pd.read_csv(FEATURE_DICTIONARY_PATH)
    feature_columns = feature_dictionary.loc[
        feature_dictionary["predictive_feature"].eq(True), "column"
    ].tolist()
    if not feature_columns:
        raise ValueError("No predictive features found in frozen feature dictionary")
    if TARGET not in frame.columns or "split" not in frame.columns:
        raise ValueError("Frozen modeling dataset is missing target or split")
    if set(frame["split"].unique()) != {"train", "validation", "test"}:
        raise ValueError("Unexpected split values")
    if "_raw_row_index" in feature_columns:
        raise ValueError("Provenance index is incorrectly included as a feature")
    if TARGET in feature_columns:
        raise ValueError("Target is incorrectly included as a feature")
    forbidden = {
        "factor",
        "segment_actual_time",
        "od_end_time",
        "start_scan_to_end_scan",
        "actual_distance_to_destination",
        "segment_osrm_time",
        "segment_osrm_distance",
        "cutoff_factor",
        "delay_ratio",
    }
    if forbidden & set(feature_columns):
        raise ValueError("Forbidden feature entered the CatBoost input set")
    missing_features = sorted(set(feature_columns) - set(frame.columns))
    if missing_features:
        raise ValueError(f"Feature columns missing from modeling data: {missing_features}")

    train = frame.loc[frame["split"].eq("train")].copy()
    validation = frame.loc[frame["split"].eq("validation")].copy()
    test = frame.loc[frame["split"].eq("test")].copy()
    X_train = prepare_features(train, feature_columns)
    X_validation = prepare_features(validation, feature_columns)
    y_train = train[TARGET].to_numpy(dtype=float)
    y_validation = validation[TARGET].to_numpy(dtype=float)

    candidates = {
        "catboost_depth6": {
            "iterations": 1500,
            "depth": 6,
            "learning_rate": 0.05,
            "l2_leaf_reg": 5.0,
            "random_strength": 1.0,
            "bagging_temperature": 1.0,
        },
        "catboost_depth8": {
            "iterations": 1500,
            "depth": 8,
            "learning_rate": 0.05,
            "l2_leaf_reg": 5.0,
            "random_strength": 1.0,
            "bagging_temperature": 1.0,
        },
        "catboost_depth10": {
            "iterations": 1500,
            "depth": 10,
            "learning_rate": 0.04,
            "l2_leaf_reg": 8.0,
            "random_strength": 1.0,
            "bagging_temperature": 1.0,
        },
    }
    models = {}
    validation_results = {}
    for name, params in candidates.items():
        model = CatBoostRegressor(
            **params,
            loss_function="RMSE",
            eval_metric="MAE",
            random_seed=SEED,
            verbose=False,
            allow_writing_files=False,
            thread_count=4,
        )
        model.fit(
            X_train,
            y_train,
            cat_features=CAT_FEATURES,
            eval_set=(X_validation, y_validation),
            use_best_model=True,
            early_stopping_rounds=100,
            verbose=False,
        )
        validation_prediction = model.predict(X_validation)
        validation_results[name] = metric_values(
            y_validation, validation_prediction
        )
        validation_results[name]["best_iteration"] = int(model.get_best_iteration())
        models[name] = model

    selected_name = min(
        validation_results,
        key=lambda name: (
            validation_results[name]["mae"],
            validation_results[name]["rmse"],
            name,
        ),
    )
    selected_model = models[selected_name]
    selected_params = {
        "candidate": selected_name,
        "seed": SEED,
        "cat_features": CAT_FEATURES,
        "feature_columns": feature_columns,
        "params": candidates[selected_name],
        "best_iteration": validation_results[selected_name]["best_iteration"],
        "training_rows": len(train),
        "validation_rows": len(validation),
        "test_rows": len(test),
    }
    selected_model.save_model(OUTPUT_DIR / "catboost_actual_time.cbm")

    X_test = prepare_features(test, feature_columns)
    test["prediction"] = selected_model.predict(X_test)
    test["osrm_prediction"] = test["osrm_time"]
    test["od_pair"] = test["source_center"] + " -> " + test["destination_center"]
    test = add_analysis_columns(test)
    test_metrics = frame_metrics(test, "prediction")
    osrm_metrics = metric_values(
        test[TARGET].to_numpy(dtype=float),
        test["osrm_prediction"].to_numpy(dtype=float),
    )
    with OSRM_METRICS_PATH.open(encoding="utf-8") as file:
        frozen_osrm = json.load(file)["metrics"]
    for key in ["mae", "rmse", "median_absolute_error", "p90_absolute_error", "p95_absolute_error", "within_15_percent"]:
        if not np.isclose(osrm_metrics[key], frozen_osrm[key], rtol=1e-10, atol=1e-10):
            raise ValueError(f"Frozen OSRM metric mismatch for {key}")

    comparison_rows = []
    for key in [
        "mae",
        "rmse",
        "median_absolute_error",
        "p90_absolute_error",
        "p95_absolute_error",
        "within_15_percent",
    ]:
        osrm_value = osrm_metrics[key]
        model_value = test_metrics[key]
        absolute_improvement = (
            osrm_value - model_value
            if key != "within_15_percent"
            else model_value - osrm_value
        )
        percentage_improvement = absolute_improvement / abs(osrm_value)
        comparison_rows.append(
            {
                "metric": key,
                "osrm": osrm_value,
                "catboost": model_value,
                "absolute_improvement": absolute_improvement,
                "percentage_improvement": percentage_improvement,
            }
        )
    comparison = pd.DataFrame(comparison_rows)
    comparison.to_csv(OUTPUT_DIR / "catboost_vs_osrm_comparison.csv", index=False)

    residual = test["residual_actual_minus_prediction"].to_numpy(dtype=float)
    absolute_residual = np.abs(residual)
    residual_summary = {
        "mean": float(np.mean(residual)),
        "median": float(np.median(residual)),
        "underprediction_rate": float(np.mean(residual > 0)),
        "overprediction_rate": float(np.mean(residual < 0)),
        "p90_absolute_error": float(np.percentile(absolute_residual, 90)),
        "p95_absolute_error": float(np.percentile(absolute_residual, 95)),
        "max_absolute_error": float(np.max(absolute_residual)),
    }
    ratio = test[TARGET].to_numpy(dtype=float) / test["osrm_time"].to_numpy(dtype=float)
    ratio_summary = {
        "median_actual_over_osrm": float(np.median(ratio)),
        "mean_actual_over_osrm": float(np.mean(ratio)),
    }
    analyses = {
        "route_type": grouped_metrics(test, "route_type", "route_type"),
        "time_of_day": grouped_metrics(
            test, "time_of_day", "time_of_day", TIME_OF_DAY_ORDER
        ),
        "distance_bucket": grouped_metrics(
            test, "distance_bucket", "distance_bucket", DISTANCE_BUCKET_ORDER
        ),
        "source_destination": source_destination_metrics(test),
    }
    error_analysis = pd.concat(analyses.values(), ignore_index=True)
    error_analysis.to_csv(OUTPUT_DIR / "catboost_error_analysis.csv", index=False)
    test[
        [
            "od_leg_id",
            "trip_uuid",
            "_raw_row_index",
            "route_type",
            "source_center",
            "destination_center",
            "actual_time",
            "osrm_prediction",
            "prediction",
            "residual_actual_minus_prediction",
            "absolute_error",
            "relative_error",
            "time_of_day",
            "distance_bucket",
        ]
    ].to_csv(OUTPUT_DIR / "catboost_test_predictions.csv", index=False)

    feature_importance = pd.DataFrame(
        {
            "feature": feature_columns,
            "importance": selected_model.get_feature_importance(
                type="PredictionValuesChange"
            ),
        }
    ).sort_values("importance", ascending=False)
    feature_importance.to_csv(
        OUTPUT_DIR / "catboost_feature_importance.csv", index=False
    )
    with (OUTPUT_DIR / "catboost_metrics.json").open("w", encoding="utf-8") as file:
        json.dump(
            {
                "model": "CatBoostRegressor",
                "selected_parameters": selected_params,
                "validation_results": validation_results,
                "test_metrics": test_metrics,
                "osrm_metrics": osrm_metrics,
                "residual_summary": residual_summary,
                "ratio_summary": ratio_summary,
            },
            file,
            indent=2,
        )
    with (OUTPUT_DIR / "catboost_residual_summary.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(residual_summary, file, indent=2)
    write_report(
        selected_params,
        validation_results,
        test_metrics,
        osrm_metrics,
        comparison,
        ratio_summary,
        analyses,
        residual_summary,
        feature_importance,
    )
    print(f"Training rows: {len(train)}")
    print(f"Validation rows: {len(validation)}")
    print(f"Test rows: {len(test)}")
    print(f"Selected model: {selected_name}")
    print(f"Validation MAE: {validation_results[selected_name]['mae']:.6f}")
    print(f"Test MAE: {test_metrics['mae']:.6f}")
    print("Conventional ML validation: PASS")


if __name__ == "__main__":
    main()
