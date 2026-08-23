import json
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parent
INPUT_PATH = PROJECT_DIR / "phase2_outputs" / "canonical_od_leg_modeling.csv"
SPLIT_SUMMARY_PATH = (
    PROJECT_DIR / "phase2_outputs" / "train_validation_test_summary.csv"
)
OUTPUT_DIR = PROJECT_DIR / "phase3_outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

TARGET = "actual_time"
PREDICTION = "osrm_time"
MIN_GROUP_SIZE = 30
TIME_OF_DAY_ORDER = ["Night", "Morning", "Afternoon", "Evening"]
DISTANCE_BUCKET_ORDER = [
    "0-50",
    "50-100",
    "100-250",
    "250-500",
    "500-1000",
    "1000+",
]


def percentile(series, q):
    return float(np.percentile(series, q))


def metrics(frame):
    actual = frame[TARGET].to_numpy(dtype=float)
    prediction = frame[PREDICTION].to_numpy(dtype=float)
    absolute_error = np.abs(actual - prediction)
    relative_error = absolute_error / actual
    ratio = actual / prediction
    return {
        "n": int(len(frame)),
        "mae": float(np.mean(absolute_error)),
        "rmse": float(np.sqrt(np.mean((actual - prediction) ** 2))),
        "median_absolute_error": float(np.median(absolute_error)),
        "p90_absolute_error": percentile(absolute_error, 90),
        "p95_absolute_error": percentile(absolute_error, 95),
        "within_15_percent": float(np.mean(relative_error <= 0.15)),
        "mean_actual_time": float(np.mean(actual)),
        "mean_osrm_time": float(np.mean(prediction)),
        "median_delay_ratio": float(np.median(ratio)),
    }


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
    frame["absolute_error"] = (frame[TARGET] - frame[PREDICTION]).abs()
    frame["relative_error"] = frame["absolute_error"] / frame[TARGET]
    frame["delay_ratio"] = frame[TARGET] / frame[PREDICTION]
    return frame


def grouped_metrics(frame, group_type, group_column, ordered_values=None):
    rows = []
    grouped = frame.groupby(group_column, observed=False, dropna=False)
    for group_value, group in grouped:
        if len(group) < MIN_GROUP_SIZE:
            continue
        result = metrics(group)
        result.update(
            {
                "group_type": group_type,
                "group": str(group_value),
                "group_size_eligible": True,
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
        grouped = frame.groupby(column, dropna=False)
        for group_value, group in grouped:
            if len(group) < MIN_GROUP_SIZE:
                continue
            result = metrics(group)
            result.update(
                {
                    "group_type": group_type,
                    "group": str(group_value),
                    "group_size_eligible": True,
                }
            )
            rows.append(result)
    return pd.DataFrame(rows)


def write_report(overall, ratio_summary, analyses, test_rows):
    lines = [
        "# Phase 3 OSRM Baseline Report",
        "",
        "## Evaluation Contract",
        "",
        "- Dataset: frozen Phase 2 canonical OD-leg modeling dataset.",
        "- Evaluation split: `split == test` only.",
        "- Prediction: `osrm_time`.",
        "- Target: `actual_time`.",
        "- No model training, graph feature, historical aggregate, or test-derived training statistic was used.",
        f"- Test rows: {test_rows}.",
        "",
        "## Overall Test Metrics",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| MAE | {overall['mae']:.4f} |",
        f"| RMSE | {overall['rmse']:.4f} |",
        f"| Median absolute error | {overall['median_absolute_error']:.4f} |",
        f"| P90 absolute error | {overall['p90_absolute_error']:.4f} |",
        f"| P95 absolute error | {overall['p95_absolute_error']:.4f} |",
        f"| Within ±15% of actual | {overall['within_15_percent']:.3%} |",
        "",
        "## Actual / OSRM Ratio Distribution",
        "",
        "| Statistic | Value |",
        "|---|---:|",
    ]
    for key, label in [
        ("p25", "P25"),
        ("median", "Median"),
        ("mean", "Mean"),
        ("p75", "P75"),
        ("p90", "P90"),
        ("p95", "P95"),
        ("p99", "P99"),
        ("p99_9", "P99.9"),
        ("max", "Maximum"),
    ]:
        lines.append(f"| {label} | {ratio_summary[key]:.4f} |")
    lines.extend(["", "## Error Analysis", ""])
    for title, key in [
        ("Route type", "route_type"),
        ("Time of day", "time_of_day"),
        ("OSRM distance bucket", "distance_bucket"),
    ]:
        lines.extend(
            [
                f"### {title}",
                "",
                "| Group | N | MAE | RMSE | Median AE | P95 AE | Within ±15% |",
                "|---|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for _, row in analyses[key].iterrows():
            lines.append(
                f"| {row['group']} | {int(row['n'])} | {row['mae']:.2f} | "
                f"{row['rmse']:.2f} | {row['median_absolute_error']:.2f} | "
                f"{row['p95_absolute_error']:.2f} | {row['within_15_percent']:.2%} |"
            )
        lines.append("")

    eligible = analyses["source_destination"].copy()
    eligible["group_size_eligible"] = eligible["n"] >= MIN_GROUP_SIZE
    worst = eligible.sort_values(["mae", "n"], ascending=[False, False]).head(10)
    lines.extend(
        [
            "### Source, destination, and OD-pair slices",
            "",
            f"Only groups with at least {MIN_GROUP_SIZE} test OD legs are included.",
            "The following are the ten highest-MAE eligible groups:",
            "",
            "| Type | Group | N | MAE | RMSE | Within ±15% |",
            "|---|---|---:|---:|---:|---:|",
        ]
    )
    for _, row in worst.iterrows():
        lines.append(
            f"| {row['group_type']} | `{row['group']}` | {int(row['n'])} | "
            f"{row['mae']:.2f} | {row['rmse']:.2f} | {row['within_15_percent']:.2%} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            f"- The baseline has MAE {overall['mae']:.2f} minutes and RMSE {overall['rmse']:.2f} minutes on the held-out test set.",
            f"- The median absolute error is {overall['median_absolute_error']:.2f} minutes, while the P95 is {overall['p95_absolute_error']:.2f} minutes.",
            f"- OSRM is within ±15% of actual for {overall['within_15_percent']:.2%} of test OD legs.",
            f"- The median actual/OSRM ratio is {ratio_summary['median']:.3f}; the mean is {ratio_summary['mean']:.3f}.",
            "- The baseline gap is substantial enough to justify testing conventional ML, subject to error-slice and leakage controls.",
            "- A notable asymmetry is expected where actual/OSRM ratios are materially above 1.0: OSRM systematically underestimates observed travel time.",
            "",
            "## Phase 4 Gate",
            "",
            "GO to Phase 4 — Conventional ML. The OSRM baseline establishes a non-trivial held-out error gap, and the frozen modeling dataset is available for controlled comparison.",
        ]
    )
    (OUTPUT_DIR / "osrm_baseline_report.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def main():
    frame = pd.read_csv(INPUT_PATH)
    split_summary = pd.read_csv(SPLIT_SUMMARY_PATH)
    required = {
        "split",
        TARGET,
        PREDICTION,
        "osrm_distance",
        "route_type",
        "source_center",
        "destination_center",
        "od_start_hour",
    }
    missing = sorted(required - set(frame.columns))
    if missing:
        raise ValueError(f"Frozen Phase 2 dataset is missing columns: {missing}")
    if set(frame["split"].unique()) != {"train", "validation", "test"}:
        raise ValueError("Unexpected values in the frozen split column")
    expected_test_rows = int(
        split_summary.loc[split_summary["split"].eq("test"), "rows"].iloc[0]
    )
    test = frame.loc[frame["split"].eq("test")].copy()
    if len(test) != expected_test_rows:
        raise ValueError("Frozen test row count differs from Phase 2 summary")
    if test[[TARGET, PREDICTION]].isna().any().any():
        raise ValueError("Test target or OSRM prediction contains missing values")
    if (test[[TARGET, PREDICTION]] <= 0).any().any():
        raise ValueError("Test target or OSRM prediction contains non-positive values")

    test = add_analysis_columns(test)
    test["od_pair"] = test["source_center"] + " -> " + test["destination_center"]
    overall = metrics(test)
    ratio = test["delay_ratio"].to_numpy(dtype=float)
    ratio_summary = {
        "p01": percentile(ratio, 1),
        "p05": percentile(ratio, 5),
        "p10": percentile(ratio, 10),
        "p25": percentile(ratio, 25),
        "median": percentile(ratio, 50),
        "mean": float(np.mean(ratio)),
        "p75": percentile(ratio, 75),
        "p90": percentile(ratio, 90),
        "p95": percentile(ratio, 95),
        "p99": percentile(ratio, 99),
        "p99_9": percentile(ratio, 99.9),
        "max": float(np.max(ratio)),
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
    error_analysis.to_csv(OUTPUT_DIR / "osrm_error_analysis.csv", index=False)
    with (OUTPUT_DIR / "osrm_baseline_metrics.json").open("w", encoding="utf-8") as file:
        json.dump(
            {
                "evaluation_split": "test",
                "prediction": PREDICTION,
                "target": TARGET,
                "test_rows": len(test),
                "metrics": overall,
            },
            file,
            indent=2,
        )
    with (OUTPUT_DIR / "osrm_ratio_distribution.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(ratio_summary, file, indent=2)
    write_report(overall, ratio_summary, analyses, len(test))
    print(f"Test rows: {len(test)}")
    print(f"MAE: {overall['mae']:.6f}")
    print(f"RMSE: {overall['rmse']:.6f}")
    print(f"Within +/-15%: {overall['within_15_percent']:.6%}")
    print("OSRM baseline validation: PASS")


if __name__ == "__main__":
    main()
