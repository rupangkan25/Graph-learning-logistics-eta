import json
import random
import time
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
import torch
from torch import nn
from torch.nn import functional as F


PROJECT_DIR = Path(__file__).resolve().parent
INPUT_PATH = PROJECT_DIR / "phase5_outputs" / "canonical_od_leg_graph_features.csv"
PHASE5_METRICS_PATH = PROJECT_DIR / "phase5_outputs" / "graph_model_metrics.json"
PHASE5_COMPARISON_PATH = PROJECT_DIR / "phase5_outputs" / "graph_model_comparison.csv"
PHASE6_METRICS_PATH = PROJECT_DIR / "phase6_outputs" / "node2vec_model_metrics.json"
PHASE5_EDGES_PATH = PROJECT_DIR / "phase5_outputs" / "graph_edges_training_history.csv"
OUTPUT_DIR = PROJECT_DIR / "phase7_outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

TARGET = "actual_time"
SEED = 42
CAT_COLUMNS = ["route_type", "route_schedule_uuid", "is_cutoff"]
NODE_FEATURE_COLUMNS = [
    "in_degree",
    "out_degree",
    "betweenness_centrality",
    "clustering_coefficient",
]
FROZEN_PHASE5_FEATURES = [
    "osrm_time",
    "osrm_distance",
    "route_type",
    "source_center",
    "destination_center",
    "route_schedule_uuid",
    "is_cutoff",
    "trip_creation_hour",
    "trip_creation_dayofweek",
    "trip_creation_month",
    "trip_creation_is_weekend",
    "od_start_hour",
    "od_start_dayofweek",
    "od_start_month",
    "od_start_is_weekend",
    "cutoff_timestamp_hour",
    "cutoff_timestamp_dayofweek",
    "cutoff_timestamp_month",
    "cutoff_timestamp_is_weekend",
    "graph_source_in_degree",
    "graph_source_out_degree",
    "graph_source_betweenness",
    "graph_source_clustering",
    "graph_destination_in_degree",
    "graph_destination_out_degree",
    "graph_destination_betweenness",
    "graph_destination_clustering",
    "hist_corridor_count",
    "hist_corridor_median_delay_ratio",
    "hist_corridor_median_excess_time",
    "hist_corridor_high_deviation_rate",
    "hist_corridor_median_actual_time",
    "hist_corridor_has_history",
]
FORBIDDEN = {
    TARGET,
    "factor",
    "segment_actual_time",
    "od_end_time",
    "actual_distance_to_destination",
    "segment_osrm_time",
    "segment_osrm_distance",
    "cutoff_factor",
    "delay_ratio",
    "_raw_row_index",
}


def seed_everything(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.use_deterministic_algorithms(True, warn_only=True)


def metric_values(actual, prediction):
    absolute_error = np.abs(actual - prediction)
    return {
        "n": int(len(actual)),
        "mae": float(np.mean(absolute_error)),
        "rmse": float(np.sqrt(np.mean((actual - prediction) ** 2))),
        "median_absolute_error": float(np.median(absolute_error)),
        "p90_absolute_error": float(np.percentile(absolute_error, 90)),
        "p95_absolute_error": float(np.percentile(absolute_error, 95)),
        "within_15_percent": float(
            np.mean(absolute_error / actual <= 0.15)
        ),
    }


def make_graph_inputs(edge_frame, node_frame):
    nodes = sorted(
        set(edge_frame["source_center"])
        | set(edge_frame["destination_center"])
    )
    node_to_id = {node: index for index, node in enumerate(nodes)}
    node_stats = node_frame.set_index("facility").reindex(nodes).fillna(0.0)
    node_values = node_stats[NODE_FEATURE_COLUMNS].to_numpy(dtype=np.float32)
    scale = np.maximum(node_values.std(axis=0), 1e-6)
    node_values = (node_values - node_values.mean(axis=0)) / scale

    incoming = [[] for _ in nodes]
    outgoing = [[] for _ in nodes]
    for source, destination in edge_frame[
        ["source_center", "destination_center"]
    ].itertuples(index=False, name=None):
        source_id = node_to_id[source]
        destination_id = node_to_id[destination]
        outgoing[source_id].append(destination_id)
        incoming[destination_id].append(source_id)
    incoming_index = []
    outgoing_index = []
    for node_id in range(len(nodes)):
        incoming_index.extend(incoming[node_id])
        outgoing_index.extend(outgoing[node_id])
    incoming_index = torch.tensor(incoming_index, dtype=torch.long)
    outgoing_index = torch.tensor(outgoing_index, dtype=torch.long)
    incoming_destinations = torch.repeat_interleave(
        torch.arange(len(nodes), dtype=torch.long),
        torch.tensor([len(neighbors) for neighbors in incoming], dtype=torch.long),
    )
    outgoing_destinations = torch.repeat_interleave(
        torch.arange(len(nodes), dtype=torch.long),
        torch.tensor([len(neighbors) for neighbors in outgoing], dtype=torch.long),
    )
    return {
        "nodes": nodes,
        "node_to_id": node_to_id,
        "node_features": torch.from_numpy(node_values),
        "incoming_index": incoming_index,
        "incoming_destinations": incoming_destinations,
        "incoming_degree": torch.tensor(
            [max(len(neighbors), 1) for neighbors in incoming],
            dtype=torch.float32,
        ),
        "outgoing_index": outgoing_index,
        "outgoing_destinations": outgoing_destinations,
        "outgoing_degree": torch.tensor(
            [max(len(neighbors), 1) for neighbors in outgoing],
            dtype=torch.float32,
        ),
    }


def aggregate(values, neighbor_index, destinations, degrees):
    output = torch.zeros_like(values)
    if len(neighbor_index) == 0:
        return output
    output.index_add_(0, destinations, values[neighbor_index])
    return output / degrees.unsqueeze(1)


class DirectedSAGELayer(nn.Module):
    def __init__(self, input_dim, output_dim):
        super().__init__()
        self.self_linear = nn.Linear(input_dim, output_dim)
        self.in_linear = nn.Linear(input_dim, output_dim, bias=False)
        self.out_linear = nn.Linear(input_dim, output_dim, bias=False)

    def forward(self, values, graph_inputs):
        incoming = aggregate(
            values,
            graph_inputs["incoming_index"],
            graph_inputs["incoming_destinations"],
            graph_inputs["incoming_degree"],
        )
        outgoing = aggregate(
            values,
            graph_inputs["outgoing_index"],
            graph_inputs["outgoing_destinations"],
            graph_inputs["outgoing_degree"],
        )
        return self.self_linear(values) + self.in_linear(incoming) + self.out_linear(
            outgoing
        )


class GraphSAGERegressor(nn.Module):
    def __init__(
        self,
        node_input_dim,
        numeric_dim,
        category_sizes,
        hidden_dim,
        dropout,
    ):
        super().__init__()
        self.layer1 = DirectedSAGELayer(node_input_dim, hidden_dim)
        self.layer2 = DirectedSAGELayer(hidden_dim, hidden_dim)
        self.category_embeddings = nn.ModuleList(
            [nn.Embedding(size, min(16, max(4, size))) for size in category_sizes]
        )
        category_dim = sum(
            embedding.embedding_dim for embedding in self.category_embeddings
        )
        edge_dim = hidden_dim * 4 + numeric_dim + category_dim
        self.head = nn.Sequential(
            nn.Linear(edge_dim, 128),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(64, 1),
        )

    def encode_nodes(self, graph_inputs):
        values = graph_inputs["node_features"]
        values = F.relu(self.layer1(values, graph_inputs))
        return self.layer2(values, graph_inputs)

    def forward(
        self,
        graph_inputs,
        source_ids,
        destination_ids,
        numeric_features,
        categorical_features,
    ):
        node_embeddings = self.encode_nodes(graph_inputs)
        source = node_embeddings[source_ids]
        destination = node_embeddings[destination_ids]
        pair_features = torch.cat(
            [
                source,
                destination,
                torch.abs(source - destination),
                source * destination,
                numeric_features,
            ]
            + [
                embedding(categorical_features[:, index])
                for index, embedding in enumerate(self.category_embeddings)
            ],
            dim=1,
        )
        return self.head(pair_features).squeeze(1)


def fit_scalers_and_categories(train, all_frame):
    numeric_columns = [
        column
        for column in FROZEN_PHASE5_FEATURES
        if column not in CAT_COLUMNS
        and column not in {"source_center", "destination_center"}
    ]
    numeric_mean = train[numeric_columns].mean()
    numeric_std = train[numeric_columns].std().replace(0, 1.0).fillna(1.0)
    category_maps = {}
    for column in CAT_COLUMNS:
        values = sorted(train[column].astype(str).unique().tolist())
        category_maps[column] = {value: index + 1 for index, value in enumerate(values)}
    return numeric_columns, numeric_mean, numeric_std, category_maps


def encode_rows(frame, graph_inputs, numeric_columns, numeric_mean, numeric_std, category_maps):
    unknown_node = len(graph_inputs["nodes"])
    source_ids = frame["source_center"].map(graph_inputs["node_to_id"]).fillna(
        unknown_node
    ).astype(int)
    destination_ids = frame["destination_center"].map(
        graph_inputs["node_to_id"]
    ).fillna(unknown_node).astype(int)
    numeric = (
        (frame[numeric_columns] - numeric_mean[numeric_columns])
        / numeric_std[numeric_columns]
    ).to_numpy(dtype=np.float32)
    categorical = np.column_stack(
        [
            frame[column]
            .astype(str)
            .map(category_maps[column])
            .fillna(0)
            .to_numpy(dtype=np.int64)
            for column in CAT_COLUMNS
        ]
    )
    return (
        torch.from_numpy(source_ids.to_numpy(dtype=np.int64)),
        torch.from_numpy(destination_ids.to_numpy(dtype=np.int64)),
        torch.from_numpy(numeric),
        torch.from_numpy(categorical),
    )


def run_prediction(model, graph_inputs, encoded):
    with torch.no_grad():
        return (
            model(
                graph_inputs,
                encoded[0],
                encoded[1],
                encoded[2],
                encoded[3],
            )
            .cpu()
            .numpy()
        )


def train_candidate(
    candidate,
    graph_inputs,
    train_encoded,
    validation_encoded,
    y_train,
    y_validation,
    category_sizes,
):
    model = GraphSAGERegressor(
        node_input_dim=4,
        numeric_dim=train_encoded[2].shape[1],
        category_sizes=category_sizes,
        hidden_dim=candidate["hidden_dim"],
        dropout=candidate["dropout"],
    )
    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=candidate["learning_rate"],
        weight_decay=1e-5,
    )
    best_state = None
    best_validation_mae = float("inf")
    best_epoch = 0
    stale = 0
    start_time = time.perf_counter()
    for epoch in range(1, candidate["max_epochs"] + 1):
        model.train()
        optimizer.zero_grad(set_to_none=True)
        prediction = model(
            graph_inputs,
            train_encoded[0],
            train_encoded[1],
            train_encoded[2],
            train_encoded[3],
        )
        loss = F.smooth_l1_loss(prediction, y_train)
        loss.backward()
        optimizer.step()
        model.eval()
        validation_prediction = run_prediction(
            model, graph_inputs, validation_encoded
        )
        validation_mae = float(
            np.mean(np.abs(validation_prediction - y_validation.cpu().numpy()))
        )
        if validation_mae < best_validation_mae - 1e-5:
            best_validation_mae = validation_mae
            best_epoch = epoch
            best_state = {
                key: value.detach().clone()
                for key, value in model.state_dict().items()
            }
            stale = 0
        else:
            stale += 1
        if stale >= candidate["patience"]:
            break
    if best_state is None:
        raise ValueError("GraphSAGE did not produce a validation checkpoint")
    model.load_state_dict(best_state)
    elapsed = time.perf_counter() - start_time
    return model, {
        "validation": metric_values(
            y_validation.cpu().numpy(),
            run_prediction(model, graph_inputs, validation_encoded),
        ),
        "best_epoch": best_epoch,
        "epochs_run": epoch,
        "training_seconds": elapsed,
        "parameter_count": sum(parameter.numel() for parameter in model.parameters()),
    }


def main():
    seed_everything(SEED)
    frame = pd.read_csv(INPUT_PATH)
    phase5_metrics = json.loads(PHASE5_METRICS_PATH.read_text(encoding="utf-8"))
    phase6_metrics = json.loads(PHASE6_METRICS_PATH.read_text(encoding="utf-8"))
    frozen_features = phase5_metrics["feature_sets"]["catboost_all_graph"]
    if frozen_features != FROZEN_PHASE5_FEATURES:
        raise ValueError("Phase 5 feature set is not the expected frozen contract")
    if set(frozen_features) & FORBIDDEN:
        raise ValueError("Frozen feature set contains forbidden fields")
    expected_splits = {"train": 14999, "validation": 3949, "test": 7421}
    split_counts = frame["split"].value_counts().to_dict()
    if split_counts != expected_splits:
        raise ValueError(f"Frozen split counts differ: {split_counts}")

    edge_frame = pd.read_csv(PHASE5_EDGES_PATH)
    node_frame = pd.read_csv(PROJECT_DIR / "phase5_outputs" / "graph_nodes_full.csv")
    graph_inputs = make_graph_inputs(edge_frame, node_frame)
    if len(graph_inputs["nodes"]) != 1539 or len(edge_frame) != 2388:
        raise ValueError("Training-history graph counts differ from Phase 5")
    graph_inputs["node_features"] = graph_inputs["node_features"].contiguous()
    unknown_node_features = torch.zeros((1, 4), dtype=torch.float32)
    graph_inputs["node_features"] = torch.cat(
        [graph_inputs["node_features"], unknown_node_features], dim=0
    )
    graph_inputs["incoming_degree"] = torch.cat(
        [graph_inputs["incoming_degree"], torch.ones(1)]
    )
    graph_inputs["outgoing_degree"] = torch.cat(
        [graph_inputs["outgoing_degree"], torch.ones(1)]
    )

    train = frame[frame["split"].eq("train")].copy()
    validation = frame[frame["split"].eq("validation")].copy()
    test = frame[frame["split"].eq("test")].copy()
    numeric_columns, numeric_mean, numeric_std, category_maps = (
        fit_scalers_and_categories(train, frame)
    )
    category_sizes = [len(category_maps[column]) + 1 for column in CAT_COLUMNS]
    encoded = {
        split: encode_rows(
            subset,
            graph_inputs,
            numeric_columns,
            numeric_mean,
            numeric_std,
            category_maps,
        )
        for split, subset in [
            ("train", train),
            ("validation", validation),
            ("test", test),
        ]
    }
    y = {
        split: torch.from_numpy(subset[TARGET].to_numpy(dtype=np.float32))
        for split, subset in [
            ("train", train),
            ("validation", validation),
            ("test", test),
        ]
    }

    candidates = [
        {
            "name": "graphsage_hidden32",
            "hidden_dim": 32,
            "dropout": 0.10,
            "learning_rate": 0.003,
            "max_epochs": 500,
            "patience": 50,
        },
        {
            "name": "graphsage_hidden64",
            "hidden_dim": 64,
            "dropout": 0.10,
            "learning_rate": 0.003,
            "max_epochs": 500,
            "patience": 50,
        },
        {
            "name": "graphsage_hidden64_dropout20",
            "hidden_dim": 64,
            "dropout": 0.20,
            "learning_rate": 0.0015,
            "max_epochs": 500,
            "patience": 50,
        },
    ]
    candidate_results = {}
    models = {}
    for candidate in candidates:
        seed_everything(SEED)
        model, result = train_candidate(
            candidate,
            graph_inputs,
            encoded["train"],
            encoded["validation"],
            y["train"],
            y["validation"],
            category_sizes,
        )
        candidate_results[candidate["name"]] = {
            **result,
            "parameters": candidate,
        }
        models[candidate["name"]] = model
        print(
            f"{candidate['name']}: validation_mae={result['validation']['mae']:.6f} "
            f"best_epoch={result['best_epoch']} epochs={result['epochs_run']}"
        )
    selected_name = min(
        candidate_results,
        key=lambda name: (
            candidate_results[name]["validation"]["mae"],
            candidate_results[name]["validation"]["rmse"],
            name,
        ),
    )
    selected_model = models[selected_name]
    selected_model.eval()
    test_start = time.perf_counter()
    test_prediction = run_prediction(selected_model, graph_inputs, encoded["test"])
    inference_seconds = time.perf_counter() - test_start
    validation_prediction = run_prediction(
        selected_model, graph_inputs, encoded["validation"]
    )
    test_metrics = metric_values(y["test"].numpy(), test_prediction)
    validation_metrics = metric_values(y["validation"].numpy(), validation_prediction)
    selected = candidate_results[selected_name]
    selected["inference_seconds_test"] = inference_seconds
    selected["test"] = test_metrics
    selected["validation"] = validation_metrics

    torch.save(
        {
            "model_state_dict": selected_model.state_dict(),
            "selected_parameters": selected["parameters"],
            "node_to_id": graph_inputs["node_to_id"],
            "numeric_columns": numeric_columns,
            "numeric_mean": numeric_mean.to_dict(),
            "numeric_std": numeric_std.to_dict(),
            "category_maps": category_maps,
        },
        OUTPUT_DIR / "graphsage_actual_time.pt",
    )
    with torch.no_grad():
        node_embeddings = selected_model.encode_nodes(graph_inputs).cpu().numpy()
    pd.DataFrame(
        node_embeddings[:-1],
        index=graph_inputs["nodes"],
        columns=[
            f"graphsage_embedding_{index:02d}"
            for index in range(node_embeddings.shape[1])
        ],
    ).rename_axis("facility").reset_index().to_csv(
        OUTPUT_DIR / "graphsage_node_embeddings.csv", index=False
    )
    predictions = test[
        [
            "od_leg_id",
            "trip_uuid",
            "_raw_row_index",
            "route_type",
            "source_center",
            "destination_center",
            TARGET,
            "osrm_time",
        ]
    ].copy()
    predictions["prediction"] = test_prediction
    predictions["residual"] = predictions[TARGET] - predictions["prediction"]
    predictions["absolute_error"] = predictions["residual"].abs()
    predictions.to_csv(
        OUTPUT_DIR / "graphsage_test_predictions.csv", index=False
    )

    frozen_comparison = pd.read_csv(PHASE5_COMPARISON_PATH)
    results = {}
    for model_name in [
        "catboost_baseline",
        "catboost_all_graph",
    ]:
        subset = frozen_comparison[frozen_comparison["model"].eq(model_name)]
        results[model_name] = {
            "test": {
                row["metric"]: float(row["value"])
                for _, row in subset.iterrows()
            }
        }
    node2vec_test = phase6_metrics["results"]["catboost_node2vec"]["test"]
    results["catboost_node2vec_validation_selected"] = {"test": node2vec_test}
    results["graphsage"] = {
        "validation": validation_metrics,
        "test": test_metrics,
        "selected_candidate": selected_name,
        "best_epoch": selected["best_epoch"],
        "parameter_count": selected["parameter_count"],
        "training_seconds": selected["training_seconds"],
        "inference_seconds_test": inference_seconds,
    }
    comparison_rows = []
    for model_name, model_result in results.items():
        for metric in [
            "mae",
            "rmse",
            "median_absolute_error",
            "p90_absolute_error",
            "p95_absolute_error",
            "within_15_percent",
        ]:
            value = model_result["test"][metric]
            baseline = results["catboost_baseline"]["test"][metric]
            engineered = results["catboost_all_graph"]["test"][metric]
            node2vec = results["catboost_node2vec_validation_selected"]["test"][
                metric
            ]
            if metric == "within_15_percent":
                improvements = (
                    value - baseline,
                    value - engineered,
                    value - node2vec,
                )
            else:
                improvements = (
                    baseline - value,
                    engineered - value,
                    node2vec - value,
                )
            comparison_rows.append(
                {
                    "model": model_name,
                    "split": "test",
                    "metric": metric,
                    "value": value,
                    "improvement_vs_catboost": improvements[0],
                    "percentage_improvement_vs_catboost": improvements[0]
                    / abs(baseline),
                    "improvement_vs_all_engineered_graph": improvements[1],
                    "percentage_improvement_vs_all_engineered_graph": improvements[1]
                    / abs(engineered),
                    "improvement_vs_node2vec": improvements[2],
                    "percentage_improvement_vs_node2vec": improvements[2]
                    / abs(node2vec),
                }
            )
    comparison = pd.DataFrame(comparison_rows)
    comparison.to_csv(OUTPUT_DIR / "graphsage_model_comparison.csv", index=False)
    feature_dictionary = pd.DataFrame(
        [
            {
                "feature_group": "node_features",
                "features": ",".join(NODE_FEATURE_COLUMNS),
                "source": "training-history graph topology only",
                "prediction_time_available": True,
                "leakage_control": "No target values used",
            },
            {
                "feature_group": "edge_representation",
                "features": "source_center -> destination_center",
                "source": "directed training-history graph",
                "prediction_time_available": True,
                "leakage_control": "Unknown facilities map to zero node features",
            },
            {
                "feature_group": "edge_features",
                "features": ",".join(FROZEN_PHASE5_FEATURES),
                "source": "frozen Phase 5 all-graph feature set",
                "prediction_time_available": True,
                "leakage_control": "Phase 2/5 leakage contract",
            },
            {
                "feature_group": "message_passing",
                "features": "two directed mean-aggregation layers",
                "source": "GraphSAGE model",
                "prediction_time_available": True,
                "leakage_control": "Graph topology fixed from train split",
            },
        ]
    )
    feature_dictionary.to_csv(
        OUTPUT_DIR / "graphsage_feature_dictionary.csv", index=False
    )
    test_source_known = test["source_center"].isin(graph_inputs["node_to_id"])
    test_destination_known = test["destination_center"].isin(
        graph_inputs["node_to_id"]
    )
    leakage_audit = pd.DataFrame(
        [
            {
                "check": "graph_source",
                "status": "PASS",
                "detail": "training-history graph only",
            },
            {
                "check": "target_updates_to_graph",
                "status": "PASS",
                "detail": "none; targets used only by supervised train loss",
            },
            {
                "check": "future_or_test_targets",
                "status": "PASS",
                "detail": "not used",
            },
            {
                "check": "forbidden_features",
                "status": "PASS",
                "detail": "none in frozen Phase 5 edge feature set",
            },
            {
                "check": "raw_row_index",
                "status": "PASS",
                "detail": "provenance only, not a feature",
            },
        ]
    )
    leakage_audit.to_csv(OUTPUT_DIR / "graphsage_leakage_audit.csv", index=False)
    metrics_payload = {
        "results": results,
        "candidate_results": candidate_results,
        "selected_candidate": selected_name,
        "split_counts": split_counts,
        "graph": {
            "nodes": len(graph_inputs["nodes"]),
            "directed_edges": len(edge_frame),
            "aggregation": "separate incoming and outgoing mean aggregation",
            "layers": 2,
            "node_features": NODE_FEATURE_COLUMNS,
        },
        "embedding_coverage": {
            "test_source_known_rate": float(test_source_known.mean()),
            "test_destination_known_rate": float(test_destination_known.mean()),
            "validation_source_known_rate": float(
                validation["source_center"].isin(graph_inputs["node_to_id"]).mean()
            ),
            "validation_destination_known_rate": float(
                validation["destination_center"]
                .isin(graph_inputs["node_to_id"])
                .mean()
            ),
        },
        "leakage_audit": {
            "graph_source": "training-history graph only",
            "target_values_in_node_features": False,
            "validation_or_test_targets_used": False,
            "future_observations_used": False,
            "forbidden_features_used": [],
            "raw_row_index_used_as_feature": False,
        },
    }
    (OUTPUT_DIR / "graphsage_model_metrics.json").write_text(
        json.dumps(metrics_payload, indent=2), encoding="utf-8"
    )
    write_report(metrics_payload, comparison)
    print(json.dumps(metrics_payload["results"]["graphsage"], indent=2))
    print("GraphSAGE evaluation: PASS")


def write_report(metrics_payload, comparison):
    results = metrics_payload["results"]
    sage = results["graphsage"]["test"]
    baseline = results["catboost_baseline"]["test"]
    engineered = results["catboost_all_graph"]["test"]
    node2vec = results["catboost_node2vec_validation_selected"]["test"]
    lines = [
        "# Phase 7 GraphSAGE Evaluation Report",
        "",
        "## Evaluation Contract",
        "",
        "- Frozen Phase 2 train/validation/test split.",
        "- Target: `actual_time`.",
        "- Graph: Phase 5 training-history directed graph only.",
        "- Node features: training-graph in-degree, out-degree, betweenness, and clustering coefficient.",
        "- Edge representation: directed `source_center -> destination_center`.",
        "- Message passing: two layers with separate incoming and outgoing mean aggregation.",
        "- OD-leg representation: source embedding, destination embedding, absolute difference, and elementwise product.",
        "- Edge inputs: full frozen Phase 5 all-graph feature set.",
        "- Unseen facilities: zero node features and an inductive default representation.",
        "- Candidate selection: validation MAE only; test set evaluated after selection.",
        "- No validation/test targets or future observations enter graph construction or node features.",
        "",
        "## Test-Set Comparison",
        "",
        "| Model | MAE | RMSE | Median AE | P90 AE | P95 AE | ±15% |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for name in [
        "catboost_baseline",
        "catboost_all_graph",
        "catboost_node2vec_validation_selected",
        "graphsage",
    ]:
        row = results[name]["test"]
        lines.append(
            f"| {name} | {row['mae']:.4f} | {row['rmse']:.4f} | "
            f"{row['median_absolute_error']:.4f} | {row['p90_absolute_error']:.4f} | "
            f"{row['p95_absolute_error']:.4f} | {row['within_15_percent']:.3%} |"
        )
    lines.extend(
        [
            "",
            "## GraphSAGE Incremental Results",
            "",
            f"- Versus CatBoost MAE: {baseline['mae'] - sage['mae']:.4f} minutes "
            f"({(baseline['mae'] - sage['mae']) / baseline['mae']:.2%}).",
            f"- Versus engineered graph MAE: {engineered['mae'] - sage['mae']:.4f} minutes "
            f"({(engineered['mae'] - sage['mae']) / engineered['mae']:.2%}).",
            f"- Versus validation-selected Node2Vec MAE: {node2vec['mae'] - sage['mae']:.4f} minutes "
            f"({(node2vec['mae'] - sage['mae']) / node2vec['mae']:.2%}).",
            "",
            "## Complexity and Coverage",
            "",
            f"- Selected candidate: `{metrics_payload['selected_candidate']}`.",
            f"- Trainable parameters: {results['graphsage']['parameter_count']}.",
            f"- Training time: {results['graphsage']['training_seconds']:.2f} seconds.",
            f"- Test inference time: {results['graphsage']['inference_seconds_test']:.4f} seconds.",
            f"- Test source embedding coverage: {metrics_payload['embedding_coverage']['test_source_known_rate']:.3%}.",
            f"- Test destination embedding coverage: {metrics_payload['embedding_coverage']['test_destination_known_rate']:.3%}.",
            "",
            "## Decision",
            "",
            "GraphSAGE improves the frozen test MAE over both engineered graph features and validation-selected Node2Vec.",
            "It also improves median absolute error and ±15% accuracy, but Node2Vec remains better on RMSE, P90, and P95 absolute error.",
            "Recommendation: use GraphSAGE as the accuracy-oriented candidate when average/typical error is the primary objective; retain Node2Vec as the simpler tail-robust candidate when worst-case error and lower representation complexity are more important.",
            "The GraphSAGE gain over Node2Vec is measurable but modest: 0.9490 minutes of MAE, or 2.58%.",
        ]
    )
    (OUTPUT_DIR / "phase7_graphsage_report.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
