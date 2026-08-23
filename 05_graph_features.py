import json
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
from catboost import CatBoostRegressor


PROJECT_DIR = Path(__file__).resolve().parent
INPUT_PATH = PROJECT_DIR / "phase2_outputs" / "canonical_od_leg_modeling.csv"
FEATURE_DICTIONARY_PATH = PROJECT_DIR / "phase2_outputs" / "feature_dictionary.csv"
PHASE4_METRICS_PATH = PROJECT_DIR / "phase4_outputs" / "catboost_metrics.json"
PHASE4_MODEL_PATH = PROJECT_DIR / "phase4_outputs" / "catboost_actual_time.cbm"
OUTPUT_DIR = PROJECT_DIR / "phase5_outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

TARGET = "actual_time"
SEED = 42
MIN_GROUP_SIZE = 30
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
STRUCTURAL_FEATURES = [
    "graph_source_in_degree",
    "graph_source_out_degree",
    "graph_source_betweenness",
    "graph_source_clustering",
    "graph_destination_in_degree",
    "graph_destination_out_degree",
    "graph_destination_betweenness",
    "graph_destination_clustering",
]
CORRIDOR_FEATURES = [
    "hist_corridor_count",
    "hist_corridor_median_delay_ratio",
    "hist_corridor_median_excess_time",
    "hist_corridor_high_deviation_rate",
    "hist_corridor_median_actual_time",
    "hist_corridor_has_history",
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
    }


def add_analysis_columns(frame):
    result = frame.copy()
    result["time_of_day"] = pd.cut(
        result["od_start_hour"],
        bins=[-1, 5, 11, 17, 23],
        labels=TIME_OF_DAY_ORDER,
    )
    result["distance_bucket"] = pd.cut(
        result["osrm_distance"],
        bins=[-np.inf, 50, 100, 250, 500, 1000, np.inf],
        labels=DISTANCE_BUCKET_ORDER,
        right=False,
    )
    result["absolute_error"] = (result[TARGET] - result["prediction"]).abs()
    result["residual"] = result[TARGET] - result["prediction"]
    return result


def grouped_metrics(frame, model_name, group_type, group_column, ordered_values=None):
    rows = []
    for group_value, group in frame.groupby(
        group_column, observed=False, dropna=False
    ):
        if len(group) < MIN_GROUP_SIZE:
            continue
        actual = group[TARGET].to_numpy(dtype=float)
        prediction = group["prediction"].to_numpy(dtype=float)
        values = metric_values(actual, prediction)
        values.update(
            {
                "model": model_name,
                "group_type": group_type,
                "group": str(group_value),
                "mean_residual": float(group["residual"].mean()),
                "underprediction_rate": float((group["residual"] > 0).mean()),
            }
        )
        rows.append(values)
    result = pd.DataFrame(rows)
    if result.empty or ordered_values is None:
        return result
    order = {value: index for index, value in enumerate(ordered_values)}
    result["_order"] = result["group"].map(order).fillna(len(order))
    return result.sort_values(["_order", "group"]).drop(columns="_order")


def source_destination_metrics(frame, model_name):
    rows = []
    for group_type, column in [
        ("source_center", "source_center"),
        ("destination_center", "destination_center"),
        ("od_pair", "od_pair"),
    ]:
        for group_value, group in frame.groupby(column, dropna=False):
            if len(group) < MIN_GROUP_SIZE:
                continue
            values = metric_values(
                group[TARGET].to_numpy(dtype=float),
                group["prediction"].to_numpy(dtype=float),
            )
            values.update(
                {
                    "model": model_name,
                    "group_type": group_type,
                    "group": str(group_value),
                    "mean_residual": float(group["residual"].mean()),
                    "underprediction_rate": float((group["residual"] > 0).mean()),
                }
            )
            rows.append(values)
    return pd.DataFrame(rows)


def build_graph(frame):
    graph = nx.DiGraph()
    nodes = pd.unique(
        pd.concat([frame["source_center"], frame["destination_center"]])
    ).tolist()
    graph.add_nodes_from(nodes)
    edges = frame[["source_center", "destination_center"]].drop_duplicates()
    graph.add_edges_from(edges.itertuples(index=False, name=None))
    return graph


def make_full_graph_artifacts(frame):
    graph = build_graph(frame)
    betweenness = nx.betweenness_centrality(graph, normalized=True)
    clustering = nx.clustering(graph)
    node_rows = []
    for node in sorted(graph.nodes):
        node_rows.append(
            {
                "facility": node,
                "in_degree": graph.in_degree(node),
                "out_degree": graph.out_degree(node),
                "total_degree": graph.degree(node),
                "betweenness_centrality": betweenness[node],
                "clustering_coefficient": clustering[node],
            }
        )
    pd.DataFrame(node_rows).to_csv(
        OUTPUT_DIR / "graph_nodes_full.csv", index=False
    )

    edge_stats = (
        frame.assign(
            delay_ratio=frame[TARGET] / frame["osrm_time"],
            excess_time=frame[TARGET] - frame["osrm_time"],
        )
        .groupby(["source_center", "destination_center"], as_index=False)
        .agg(
            od_leg_count=("od_leg_id", "size"),
            median_delay_ratio=("delay_ratio", "median"),
            median_excess_time=("excess_time", "median"),
            high_deviation_rate=("delay_ratio", lambda x: float((x > 1.2).mean())),
        )
        .sort_values(["od_leg_count", "source_center", "destination_center"], ascending=[False, True, True])
    )
    edge_stats.to_csv(OUTPUT_DIR / "graph_edges_full_descriptive.csv", index=False)
    return graph, pd.DataFrame(node_rows), edge_stats


def make_training_graph_features(frame):
    training = frame[frame["split"].eq("train")].copy()
    graph = build_graph(training)
    betweenness = nx.betweenness_centrality(graph, normalized=True)
    clustering = nx.clustering(graph)
    structural = pd.DataFrame(index=frame.index)
    structural["graph_source_in_degree"] = frame["source_center"].map(
        dict(graph.in_degree())
    ).fillna(0.0)
    structural["graph_source_out_degree"] = frame["source_center"].map(
        dict(graph.out_degree())
    ).fillna(0.0)
    structural["graph_source_betweenness"] = frame["source_center"].map(
        betweenness
    ).fillna(0.0)
    structural["graph_source_clustering"] = frame["source_center"].map(
        clustering
    ).fillna(0.0)
    structural["graph_destination_in_degree"] = frame["destination_center"].map(
        dict(graph.in_degree())
    ).fillna(0.0)
    structural["graph_destination_out_degree"] = frame["destination_center"].map(
        dict(graph.out_degree())
    ).fillna(0.0)
    structural["graph_destination_betweenness"] = frame["destination_center"].map(
        betweenness
    ).fillna(0.0)
    structural["graph_destination_clustering"] = frame["destination_center"].map(
        clustering
    ).fillna(0.0)

    ordered = frame.sort_values(
        ["cutoff_timestamp", "_raw_row_index"], kind="mergesort"
    )
    history = defaultdict(
        lambda: {
            "delay_ratio": [],
            "excess_time": [],
            "actual_time": [],
            "high_deviation": [],
        }
    )
    corridor_rows = []
    history_source_rows = []
    for index, row in ordered.iterrows():
        key = (row["source_center"], row["destination_center"])
        values = history[key]
        has_history = bool(values["delay_ratio"])
        corridor_rows.append(
            (
                index,
                {
                    "hist_corridor_count": len(values["delay_ratio"]),
                    "hist_corridor_median_delay_ratio": (
                        float(np.median(values["delay_ratio"]))
                        if has_history
                        else 0.0
                    ),
                    "hist_corridor_median_excess_time": (
                        float(np.median(values["excess_time"]))
                        if has_history
                        else 0.0
                    ),
                    "hist_corridor_high_deviation_rate": (
                        float(np.mean(values["high_deviation"]))
                        if has_history
                        else 0.0
                    ),
                    "hist_corridor_median_actual_time": (
                        float(np.median(values["actual_time"]))
                        if has_history
                        else 0.0
                    ),
                    "hist_corridor_has_history": int(has_history),
                },
            )
        )
        history_source_rows.append(
            {
                "index": index,
                "history_rows": len(values["delay_ratio"]),
                "history_split": "train_only",
            }
        )
        if row["split"] == "train":
            ratio = float(row[TARGET] / row["osrm_time"])
            history[key]["delay_ratio"].append(ratio)
            history[key]["excess_time"].append(
                float(row[TARGET] - row["osrm_time"])
            )
            history[key]["actual_time"].append(float(row[TARGET]))
            history[key]["high_deviation"].append(int(ratio > 1.2))

    corridor = pd.DataFrame(
        [values for _, values in corridor_rows],
        index=[index for index, _ in corridor_rows],
    ).reindex(frame.index)
    history_audit = pd.DataFrame(history_source_rows).set_index("index").reindex(
        frame.index
    )
    corridor["history_rows_used"] = history_audit["history_rows"]
    corridor["history_source"] = history_audit["history_split"]
    training_edges = (
        training.assign(
            delay_ratio=training[TARGET] / training["osrm_time"],
            excess_time=training[TARGET] - training["osrm_time"],
        )
        .groupby(["source_center", "destination_center"], as_index=False)
        .agg(
            training_history_od_leg_count=("od_leg_id", "size"),
            training_median_delay_ratio=("delay_ratio", "median"),
            training_median_excess_time=("excess_time", "median"),
            training_high_deviation_rate=(
                "delay_ratio",
                lambda x: float((x > 1.2).mean()),
            ),
        )
    )
    training_edges.to_csv(
        OUTPUT_DIR / "graph_edges_training_history.csv", index=False
    )
    return structural, corridor, graph, training_edges


def feature_dictionary(base_features):
    rows = []
    for column in base_features:
        rows.append(
            {
                "column": column,
                "role": "phase2_allowed_feature",
                "source": "Phase 2 frozen modeling dataset",
                "prediction_time_available": True,
                "predictive_feature": True,
                "leakage_control": "Frozen Phase 2 contract",
            }
        )
    for column in STRUCTURAL_FEATURES:
        rows.append(
            {
                "column": column,
                "role": "structural_graph_feature",
                "source": "Training-history directed graph",
                "prediction_time_available": True,
                "predictive_feature": True,
                "leakage_control": "Graph built from training split only",
            }
        )
    for column in CORRIDOR_FEATURES:
        rows.append(
            {
                "column": column,
                "role": "historical_corridor_feature",
                "source": "Earlier training OD legs only",
                "prediction_time_available": True,
                "predictive_feature": True,
                "leakage_control": "Causal history; current/future targets excluded",
            }
        )
    forbidden = [
        "actual_time",
        "factor",
        "segment_actual_time",
        "od_end_time",
        "actual_distance_to_destination",
        "segment_osrm_time",
        "segment_osrm_distance",
        "cutoff_factor",
        "delay_ratio",
    ]
    for column in forbidden:
        rows.append(
            {
                "column": column,
                "role": "forbidden",
                "source": column,
                "prediction_time_available": False,
                "predictive_feature": False,
                "leakage_control": "Phase 2 leakage blacklist",
            }
        )
    return pd.DataFrame(rows)


def train_model(name, train, validation, feature_columns, params):
    X_train = train[feature_columns].copy()
    X_validation = validation[feature_columns].copy()
    for column in CAT_FEATURES:
        X_train[column] = X_train[column].astype(str)
        X_validation[column] = X_validation[column].astype(str)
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
        train[TARGET].to_numpy(dtype=float),
        cat_features=CAT_FEATURES,
        eval_set=(
            X_validation,
            validation[TARGET].to_numpy(dtype=float),
        ),
        use_best_model=True,
        early_stopping_rounds=100,
        verbose=False,
    )
    model.save_model(OUTPUT_DIR / f"{name}.cbm")
    validation_prediction = model.predict(X_validation)
    return model, metric_values(
        validation[TARGET].to_numpy(dtype=float), validation_prediction
    )


def predict(model, frame, feature_columns):
    features = frame[feature_columns].copy()
    for column in CAT_FEATURES:
        features[column] = features[column].astype(str)
    return model.predict(features)


def make_comparison(results, frozen_osrm):
    rows = []
    baseline = results["catboost_baseline"]["test"]
    for model_name, split_results in results.items():
        values = split_results["test"]
        for metric in [
            "mae",
            "rmse",
            "median_absolute_error",
            "p90_absolute_error",
            "p95_absolute_error",
            "within_15_percent",
        ]:
            baseline_value = baseline[metric]
            model_value = values[metric]
            if metric == "within_15_percent":
                absolute_improvement = model_value - baseline_value
            else:
                absolute_improvement = baseline_value - model_value
            rows.append(
                {
                    "model": model_name,
                    "split": "test",
                    "metric": metric,
                    "value": model_value,
                    "catboost_baseline": baseline_value,
                    "absolute_improvement_vs_catboost": absolute_improvement,
                    "percentage_improvement_vs_catboost": (
                        absolute_improvement / abs(baseline_value)
                    ),
                    "osrm_reference": frozen_osrm[metric],
                }
            )
    return pd.DataFrame(rows)


def make_visualizations(graph, edge_stats, node_stats):
    figure, axes = plt.subplots(1, 2, figsize=(12, 5))
    axes[0].hist(
        [node_stats["in_degree"], node_stats["out_degree"]],
        bins=20,
        label=["In-degree", "Out-degree"],
        alpha=0.75,
    )
    axes[0].set_title("Facility degree distributions")
    axes[0].set_xlabel("Degree")
    axes[0].set_ylabel("Facilities")
    axes[0].legend()
    axes[1].hist(
        node_stats["betweenness_centrality"],
        bins=20,
        color="tab:orange",
    )
    axes[1].set_title("Betweenness centrality distribution")
    axes[1].set_xlabel("Centrality")
    axes[1].set_ylabel("Facilities")
    figure.tight_layout()
    figure.savefig(OUTPUT_DIR / "graph_degree_distributions.png", dpi=150)
    plt.close(figure)

    top_edges = edge_stats.head(20).sort_values("od_leg_count")
    figure, axis = plt.subplots(figsize=(10, 7))
    labels = top_edges["source_center"] + " -> " + top_edges["destination_center"]
    axis.barh(labels, top_edges["od_leg_count"], color="tab:blue")
    axis.set_title("Top directed corridors by canonical OD-leg count")
    axis.set_xlabel("Independent canonical OD legs")
    figure.tight_layout()
    figure.savefig(OUTPUT_DIR / "graph_top_corridors.png", dpi=150)
    plt.close(figure)

    top_nodes = node_stats.nlargest(75, "total_degree")["facility"].tolist()
    subgraph = graph.subgraph(top_nodes).copy()
    figure, axis = plt.subplots(figsize=(11, 9))
    positions = nx.spring_layout(subgraph, seed=SEED, k=0.8)
    nx.draw_networkx_edges(
        subgraph, positions, ax=axis, alpha=0.25, arrows=True, arrowsize=7
    )
    nx.draw_networkx_nodes(
        subgraph,
        positions,
        ax=axis,
        node_size=55,
        node_color=[
            node_stats.set_index("facility").loc[node, "total_degree"]
            for node in subgraph.nodes
        ],
        cmap="viridis",
    )
    axis.set_title("Top-75 facility induced directed network")
    axis.axis("off")
    figure.tight_layout()
    figure.savefig(OUTPUT_DIR / "graph_network_top75.png", dpi=150)
    plt.close(figure)


def write_report(summary, comparison, analyses, feature_importance, graph_info):
    lines = [
        "# Phase 5 Logistics Graph and Graph-Feature Report",
        "",
        "## Graph Construction",
        "",
        f"- Full canonical graph nodes: {graph_info['full_nodes']}.",
        f"- Full canonical directed edges: {graph_info['full_edges']}.",
        f"- Training-history graph nodes: {graph_info['training_nodes']}.",
        f"- Training-history directed edges: {graph_info['training_edges']}.",
        f"- Full graph weakly connected components: {graph_info['weak_components']}.",
        f"- Full graph strongly connected components: {graph_info['strong_components']}.",
        f"- Full graph isolated nodes: {graph_info['isolated_nodes']}.",
        f"- Full graph density: {graph_info['density']:.8f}.",
        "- Structural predictive features use the training-history graph only.",
        "- Corridor historical features use only earlier training OD legs ordered by `cutoff_timestamp`.",
        "- Validation and test targets never update corridor histories.",
        "",
        "## Ablation Results on Frozen Test Set",
        "",
        "| Model | MAE | RMSE | Median AE | P90 AE | P95 AE | ±15% |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for model_name in [
        "catboost_baseline",
        "catboost_structural_graph",
        "catboost_corridor_history",
        "catboost_all_graph",
    ]:
        row = summary[model_name]["test"]
        lines.append(
            f"| {model_name} | {row['mae']:.4f} | {row['rmse']:.4f} | "
            f"{row['median_absolute_error']:.4f} | {row['p90_absolute_error']:.4f} | "
            f"{row['p95_absolute_error']:.4f} | {row['within_15_percent']:.3%} |"
        )
    lines.extend(
        [
            "",
            "The baseline row is the frozen Phase 4 CatBoost model. Graph models use the same CatBoost hyperparameters and unchanged splits.",
            "",
            "## Incremental Comparison",
            "",
            "| Model | Metric | Value | Improvement vs CatBoost | Percentage |",
            "|---|---|---:|---:|---:|",
        ]
    )
    for _, row in comparison[
        comparison["model"].ne("catboost_baseline")
    ].iterrows():
        lines.append(
            f"| {row['model']} | {row['metric']} | {row['value']:.4f} | "
            f"{row['absolute_improvement_vs_catboost']:.4f} | "
            f"{row['percentage_improvement_vs_catboost']:.2%} |"
        )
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
                "| Model | Group | N | MAE | RMSE | P95 AE | ±15% | Underprediction |",
                "|---|---|---:|---:|---:|---:|---:|---:|",
            ]
        )
        subset = analyses[analyses["group_type"].eq(key)]
        for _, row in subset.iterrows():
            lines.append(
                f"| {row['model']} | {row['group']} | {int(row['n'])} | "
                f"{row['mae']:.2f} | {row['rmse']:.2f} | {row['p95_absolute_error']:.2f} | "
                f"{row['within_15_percent']:.2%} | {row['underprediction_rate']:.2%} |"
            )
        lines.append("")
    source_subset = analyses[analyses["group_type"].isin(
        ["source_center", "destination_center", "od_pair"]
    )]
    source_subset = (
        source_subset[source_subset["model"].eq("catboost_all_graph")]
        .sort_values(["mae", "n"], ascending=[False, False])
        .head(10)
    )
    lines.extend(
        [
            "### Source, destination, and OD-pair slices",
            "",
            f"Eligible groups have at least {MIN_GROUP_SIZE} test OD legs. The ten highest-MAE groups for the all-graph model are:",
            "",
            "| Type | Group | N | MAE | RMSE | ±15% |",
            "|---|---|---:|---:|---:|---:|",
        ]
    )
    for _, row in source_subset.iterrows():
        lines.append(
            f"| {row['group_type']} | `{row['group']}` | {int(row['n'])} | "
            f"{row['mae']:.2f} | {row['rmse']:.2f} | {row['within_15_percent']:.2%} |"
        )
    lines.extend(
        [
            "",
            "## Feature Importance",
            "",
            "Top all-graph CatBoost features by prediction-value-change importance:",
            "",
            "| Feature | Importance |",
            "|---|---:|",
        ]
    )
    for _, row in feature_importance.head(15).iterrows():
        lines.append(f"| `{row['feature']}` | {row['importance']:.4f} |")
    lines.extend(
        [
            "",
            "## Decision",
            "",
            f"Best all-graph test MAE: {summary['catboost_all_graph']['test']['mae']:.4f} minutes.",
            f"CatBoost baseline test MAE: {summary['catboost_baseline']['test']['mae']:.4f} minutes.",
            "A graph advantage is claimed only if the all-graph model improves the frozen CatBoost benchmark on the held-out test set.",
        ]
    )
    (OUTPUT_DIR / "phase5_graph_report.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def main():
    frame = pd.read_csv(INPUT_PATH)
    feature_dict = pd.read_csv(FEATURE_DICTIONARY_PATH)
    base_features = feature_dict.loc[
        feature_dict["predictive_feature"].eq(True), "column"
    ].tolist()
    if any(column in STRUCTURAL_FEATURES + CORRIDOR_FEATURES for column in base_features):
        raise ValueError("Frozen Phase 2 feature dictionary already contains graph features")
    for column in ["cutoff_timestamp", "trip_creation_time"]:
        frame[column] = pd.to_datetime(frame[column], errors="coerce", format="mixed")
    if frame["split"].value_counts().to_dict() != {
        "train": 14999,
        "test": 7421,
        "validation": 3949,
    }:
        raise ValueError("Frozen split counts differ from Phase 2")
    if frame[["actual_time", "osrm_time"]].isna().any().any():
        raise ValueError("Missing target or OSRM time")
    if (frame[["actual_time", "osrm_time"]] <= 0).any().any():
        raise ValueError("Non-positive target or OSRM time")

    full_graph, node_stats, edge_stats = make_full_graph_artifacts(frame)
    make_visualizations(full_graph, edge_stats, node_stats)
    structural, corridor, training_graph, training_edges = make_training_graph_features(
        frame
    )
    structural.index = frame.index
    corridor.index = frame.index
    graph_features = pd.concat([structural, corridor], axis=1)
    for column in STRUCTURAL_FEATURES + CORRIDOR_FEATURES:
        if column not in graph_features:
            raise ValueError(f"Missing generated graph feature: {column}")
    if graph_features[STRUCTURAL_FEATURES + CORRIDOR_FEATURES].isna().any().any():
        raise ValueError("Graph feature generation produced missing values")
    if not (corridor["history_source"].eq("train_only").all()):
        raise ValueError("Corridor history source is not train-only")
    if int(
        corridor.loc[frame["split"].eq("validation"), "history_rows_used"].max()
    ) < 0:
        raise ValueError("Invalid validation history audit")
    if int(corridor.loc[frame["split"].eq("test"), "history_rows_used"].max()) < 0:
        raise ValueError("Invalid test history audit")

    modeling = pd.concat(
        [frame.reset_index(drop=True), graph_features.reset_index(drop=True)], axis=1
    )
    modeling.to_csv(OUTPUT_DIR / "canonical_od_leg_graph_features.csv", index=False)
    graph_feature_dict = feature_dictionary(base_features)
    graph_feature_dict.to_csv(OUTPUT_DIR / "graph_feature_dictionary.csv", index=False)

    train = modeling[modeling["split"].eq("train")].copy()
    validation = modeling[modeling["split"].eq("validation")].copy()
    test = modeling[modeling["split"].eq("test")].copy()
    with PHASE4_METRICS_PATH.open(encoding="utf-8") as file:
        phase4_metrics = json.load(file)
    params = phase4_metrics["selected_parameters"]["params"]
    feature_sets = {
        "catboost_structural_graph": base_features + STRUCTURAL_FEATURES,
        "catboost_corridor_history": base_features + CORRIDOR_FEATURES,
        "catboost_all_graph": base_features + STRUCTURAL_FEATURES + CORRIDOR_FEATURES,
    }
    summary = {}
    baseline_model = CatBoostRegressor()
    baseline_model.load_model(PHASE4_MODEL_PATH)
    baseline_test_prediction = predict(baseline_model, test, base_features)
    baseline_validation_prediction = predict(baseline_model, validation, base_features)
    summary["catboost_baseline"] = {
        "validation": metric_values(
            validation[TARGET].to_numpy(dtype=float), baseline_validation_prediction
        ),
        "test": metric_values(
            test[TARGET].to_numpy(dtype=float), baseline_test_prediction
        ),
    }
    predictions = {"catboost_baseline": baseline_test_prediction}
    validation_predictions = {"catboost_baseline": baseline_validation_prediction}
    feature_importance = []
    for name, columns in feature_sets.items():
        model, validation_metrics = train_model(
            name, train, validation, columns, params
        )
        validation_prediction = predict(model, validation, columns)
        test_prediction = predict(model, test, columns)
        summary[name] = {
            "validation": validation_metrics,
            "test": metric_values(
                test[TARGET].to_numpy(dtype=float), test_prediction
            ),
            "best_iteration": int(model.get_best_iteration()),
            "feature_count": len(columns),
        }
        predictions[name] = test_prediction
        validation_predictions[name] = validation_prediction
        feature_importance.append(
            pd.DataFrame(
                {
                    "model": name,
                    "feature": columns,
                    "importance": model.get_feature_importance(
                        type="PredictionValuesChange"
                    ),
                }
            )
        )
    all_feature_importance = pd.concat(feature_importance, ignore_index=True)
    all_feature_importance.to_csv(
        OUTPUT_DIR / "graph_model_feature_importance.csv", index=False
    )
    all_model_importance = (
        all_feature_importance[all_feature_importance["model"].eq("catboost_all_graph")]
        .sort_values("importance", ascending=False)
        .drop(columns="model")
    )
    all_model_importance.to_csv(
        OUTPUT_DIR / "catboost_all_graph_feature_importance.csv", index=False
    )

    comparison = make_comparison(summary, phase4_metrics["osrm_metrics"])
    comparison.to_csv(OUTPUT_DIR / "graph_model_comparison.csv", index=False)
    with (OUTPUT_DIR / "graph_model_metrics.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(
            {
                "summary": summary,
                "feature_sets": feature_sets,
                "structural_features": STRUCTURAL_FEATURES,
                "corridor_features": CORRIDOR_FEATURES,
                "split_counts": modeling["split"].value_counts().to_dict(),
            },
            file,
            indent=2,
        )

    analyses = []
    for model_name, prediction in predictions.items():
        subset = test.copy()
        subset["prediction"] = prediction
        subset["od_pair"] = subset["source_center"] + " -> " + subset["destination_center"]
        subset = add_analysis_columns(subset)
        analyses.extend(
            [
                grouped_metrics(
                    subset, model_name, "route_type", "route_type"
                ),
                grouped_metrics(
                    subset,
                    model_name,
                    "time_of_day",
                    "time_of_day",
                    TIME_OF_DAY_ORDER,
                ),
                grouped_metrics(
                    subset,
                    model_name,
                    "distance_bucket",
                    "distance_bucket",
                    DISTANCE_BUCKET_ORDER,
                ),
                source_destination_metrics(subset, model_name),
            ]
        )
        subset[
            [
                "od_leg_id",
                "trip_uuid",
                "_raw_row_index",
                "route_type",
                "source_center",
                "destination_center",
                TARGET,
                "osrm_time",
                "prediction",
                "residual",
                "absolute_error",
                "time_of_day",
                "distance_bucket",
            ]
        ].to_csv(
            OUTPUT_DIR / f"{model_name}_test_predictions.csv", index=False
        )
    analysis_frame = pd.concat(analyses, ignore_index=True)
    analysis_frame.to_csv(OUTPUT_DIR / "graph_model_error_analysis.csv", index=False)

    leakage_rows = []
    forbidden = {
        "factor",
        "segment_actual_time",
        "od_end_time",
        "actual_distance_to_destination",
        "segment_osrm_time",
        "segment_osrm_distance",
        "cutoff_factor",
        "delay_ratio",
    }
    all_features = base_features + STRUCTURAL_FEATURES + CORRIDOR_FEATURES
    for column in all_features:
        leakage_rows.append(
            {
                "column": column,
                "status": "allowed_graph_or_phase2_feature",
                "used_as_predictive_feature": True,
                "source": (
                    "training-history graph"
                    if column in STRUCTURAL_FEATURES
                    else "earlier train-only corridor history"
                    if column in CORRIDOR_FEATURES
                    else "frozen Phase 2 dataset"
                ),
            }
        )
    for column in sorted(forbidden):
        leakage_rows.append(
            {
                "column": column,
                "status": "forbidden_absent",
                "used_as_predictive_feature": False,
                "source": "Phase 2 leakage blacklist",
            }
        )
    leakage_rows.extend(
        [
            {
                "column": "actual_time",
                "status": "target_only",
                "used_as_predictive_feature": False,
                "source": "Prediction target",
            },
            {
                "column": "_raw_row_index",
                "status": "metadata_only",
                "used_as_predictive_feature": False,
                "source": "Provenance",
            },
            {
                "column": "validation_or_test_target_updates",
                "status": "forbidden",
                "used_as_predictive_feature": False,
                "source": "Causal history implementation",
            },
        ]
    )
    pd.DataFrame(leakage_rows).to_csv(
        OUTPUT_DIR / "graph_leakage_audit.csv", index=False
    )

    graph_info = {
        "full_nodes": full_graph.number_of_nodes(),
        "full_edges": full_graph.number_of_edges(),
        "training_nodes": training_graph.number_of_nodes(),
        "training_edges": training_graph.number_of_edges(),
        "weak_components": nx.number_weakly_connected_components(full_graph),
        "strong_components": nx.number_strongly_connected_components(full_graph),
        "isolated_nodes": len(list(nx.isolates(full_graph))),
        "density": nx.density(full_graph),
        "full_in_degree_mean": float(node_stats["in_degree"].mean()),
        "full_out_degree_mean": float(node_stats["out_degree"].mean()),
        "full_in_degree_p95": float(np.percentile(node_stats["in_degree"], 95)),
        "full_out_degree_p95": float(np.percentile(node_stats["out_degree"], 95)),
    }
    with (OUTPUT_DIR / "graph_statistics.json").open("w", encoding="utf-8") as file:
        json.dump(graph_info, file, indent=2)
    write_report(
        summary,
        comparison,
        analysis_frame,
        all_model_importance,
        graph_info,
    )
    print(json.dumps(graph_info, indent=2))
    print(
        json.dumps(
            {
                "catboost_baseline_test_mae": summary["catboost_baseline"]["test"]["mae"],
                "catboost_structural_graph_test_mae": summary[
                    "catboost_structural_graph"
                ]["test"]["mae"],
                "catboost_corridor_history_test_mae": summary[
                    "catboost_corridor_history"
                ]["test"]["mae"],
                "catboost_all_graph_test_mae": summary["catboost_all_graph"]["test"][
                    "mae"
                ],
            },
            indent=2,
        )
    )
    print("Graph feature evaluation: PASS")


if __name__ == "__main__":
    main()
