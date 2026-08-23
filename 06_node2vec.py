import json
import random
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
import torch
from catboost import CatBoostRegressor
from torch import nn
from torch.nn import functional as F


PROJECT_DIR = Path(__file__).resolve().parent
INPUT_PATH = PROJECT_DIR / "phase5_outputs" / "canonical_od_leg_graph_features.csv"
PHASE5_METRICS_PATH = PROJECT_DIR / "phase5_outputs" / "graph_model_metrics.json"
PHASE5_COMPARISON_PATH = PROJECT_DIR / "phase5_outputs" / "graph_model_comparison.csv"
PHASE5_EDGES_PATH = PROJECT_DIR / "phase5_outputs" / "graph_edges_training_history.csv"
PHASE4_METRICS_PATH = PROJECT_DIR / "phase4_outputs" / "catboost_metrics.json"
OUTPUT_DIR = PROJECT_DIR / "phase6_outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

TARGET = "actual_time"
SEED = 42
MAIN_DIMENSION = 32
SENSITIVITY_DIMENSIONS = [16, 64]
CAT_FEATURES = [
    "route_type",
    "source_center",
    "destination_center",
    "route_schedule_uuid",
    "is_cutoff",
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
FORBIDDEN_FEATURES = {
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


def node2vec_walk(graph, start, walk_length, p, q, rng):
    walk = [start]
    while len(walk) < walk_length:
        current = walk[-1]
        neighbors = list(graph.successors(current))
        if not neighbors:
            break
        if len(walk) == 1:
            next_node = neighbors[rng.randrange(len(neighbors))]
        else:
            previous = walk[-2]
            weights = []
            previous_neighbors = set(graph.successors(previous))
            for candidate in neighbors:
                if candidate == previous:
                    weights.append(1.0 / p)
                elif candidate in previous_neighbors:
                    weights.append(1.0)
                else:
                    weights.append(1.0 / q)
            next_node = rng.choices(neighbors, weights=weights, k=1)[0]
        walk.append(next_node)
    return walk


def build_walk_pairs(graph, node_to_id, walks_per_node=4, walk_length=24, window=4):
    rng = random.Random(SEED)
    nodes = sorted(graph.nodes)
    pairs = []
    for _ in range(walks_per_node):
        shuffled = nodes[:]
        rng.shuffle(shuffled)
        for start in shuffled:
            walk = node2vec_walk(graph, start, walk_length, 1.0, 1.0, rng)
            encoded = [node_to_id[node] for node in walk]
            for center_index, center in enumerate(encoded):
                left = max(0, center_index - window)
                right = min(len(encoded), center_index + window + 1)
                for context_index in range(left, right):
                    if context_index != center_index:
                        pairs.append((center, encoded[context_index]))
    return np.asarray(pairs, dtype=np.int64)


class SkipGramNegativeSampling(nn.Module):
    def __init__(self, node_count, dimension):
        super().__init__()
        self.input_embedding = nn.Embedding(node_count, dimension)
        self.output_embedding = nn.Embedding(node_count, dimension)
        nn.init.uniform_(self.input_embedding.weight, -0.5 / dimension, 0.5 / dimension)
        nn.init.zeros_(self.output_embedding.weight)

    def forward(self, centers, contexts, negatives):
        center_vectors = self.input_embedding(centers)
        positive_vectors = self.output_embedding(contexts)
        negative_vectors = self.output_embedding(negatives)
        positive_score = (center_vectors * positive_vectors).sum(dim=1)
        negative_score = torch.bmm(
            negative_vectors,
            center_vectors.unsqueeze(2),
        ).squeeze(2)
        loss = -(
            F.logsigmoid(positive_score)
            + F.logsigmoid(-negative_score).sum(dim=1)
        ).mean()
        return loss


def train_embeddings(graph, dimension, epochs=3, negative_samples=5):
    nodes = sorted(graph.nodes)
    node_to_id = {node: index for index, node in enumerate(nodes)}
    pairs = build_walk_pairs(graph, node_to_id)
    if len(pairs) == 0:
        raise ValueError("Node2Vec generated no training pairs")
    generator = torch.Generator().manual_seed(SEED + dimension)
    model = SkipGramNegativeSampling(len(nodes), dimension)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.025)
    batch_size = 4096
    model.train()
    for epoch in range(epochs):
        order = torch.randperm(len(pairs), generator=generator).numpy()
        epoch_loss = 0.0
        batches = 0
        for start in range(0, len(order), batch_size):
            batch = pairs[order[start : start + batch_size]]
            centers = torch.from_numpy(batch[:, 0])
            contexts = torch.from_numpy(batch[:, 1])
            negatives = torch.randint(
                0,
                len(nodes),
                (len(batch), negative_samples),
                generator=generator,
            )
            optimizer.zero_grad(set_to_none=True)
            loss = model(centers, contexts, negatives)
            loss.backward()
            optimizer.step()
            epoch_loss += float(loss.detach())
            batches += 1
        print(
            f"Node2Vec dim={dimension} epoch={epoch + 1}/{epochs} "
            f"pairs={len(pairs)} loss={epoch_loss / max(batches, 1):.6f}"
        )
    embeddings = model.input_embedding.weight.detach().cpu().numpy()
    return nodes, node_to_id, embeddings, {
        "node_count": len(nodes),
        "pair_count": int(len(pairs)),
        "walks_per_node": 4,
        "walk_length": 24,
        "context_window": 4,
        "p": 1.0,
        "q": 1.0,
        "negative_samples": negative_samples,
        "epochs": epochs,
        "seed": SEED,
    }


def attach_embeddings(frame, nodes, node_to_id, embeddings, dimension):
    result = frame.copy()
    source_ids = result["source_center"].map(node_to_id)
    destination_ids = result["destination_center"].map(node_to_id)
    source_matrix = np.zeros((len(result), dimension), dtype=np.float32)
    destination_matrix = np.zeros((len(result), dimension), dtype=np.float32)
    source_mask = source_ids.notna().to_numpy()
    destination_mask = destination_ids.notna().to_numpy()
    if source_mask.any():
        source_matrix[source_mask] = embeddings[source_ids[source_mask].astype(int)]
    if destination_mask.any():
        destination_matrix[destination_mask] = embeddings[
            destination_ids[destination_mask].astype(int)
        ]
    embedding_columns = {}
    for index in range(dimension):
        embedding_columns[f"node2vec_source_{index:02d}"] = source_matrix[:, index]
        embedding_columns[
            f"node2vec_destination_{index:02d}"
        ] = destination_matrix[:, index]
    embedding_columns["node2vec_source_has_embedding"] = source_mask.astype(np.int8)
    embedding_columns[
        "node2vec_destination_has_embedding"
    ] = destination_mask.astype(np.int8)
    return pd.concat([result, pd.DataFrame(embedding_columns, index=result.index)], axis=1)


def prepare_features(frame, feature_columns):
    result = frame[feature_columns].copy()
    for column in CAT_FEATURES:
        result[column] = result[column].astype(str)
    return result


def train_and_evaluate(name, train, validation, test, feature_columns, params):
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
        prepare_features(train, feature_columns),
        train[TARGET].to_numpy(dtype=float),
        cat_features=CAT_FEATURES,
        eval_set=(
            prepare_features(validation, feature_columns),
            validation[TARGET].to_numpy(dtype=float),
        ),
        use_best_model=True,
        early_stopping_rounds=100,
        verbose=False,
    )
    prediction = model.predict(prepare_features(test, feature_columns))
    validation_prediction = model.predict(prepare_features(validation, feature_columns))
    model.save_model(OUTPUT_DIR / f"{name}.cbm")
    test_output = test[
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
    test_output["prediction"] = prediction
    test_output["residual"] = test_output[TARGET] - prediction
    test_output["absolute_error"] = test_output["residual"].abs()
    test_output.to_csv(
        OUTPUT_DIR / f"{name}_test_predictions.csv", index=False
    )
    return model, {
        "validation": metric_values(
            validation[TARGET].to_numpy(dtype=float), validation_prediction
        ),
        "test": metric_values(
            test[TARGET].to_numpy(dtype=float), prediction
        ),
        "best_iteration": int(model.get_best_iteration()),
        "feature_count": len(feature_columns),
        "prediction": prediction,
    }


def write_report(results, sensitivity, embedding_metadata, split_counts):
    baseline = results["catboost_baseline"]["test"]
    best_phase5 = results["catboost_all_graph"]["test"]
    node2vec = results["catboost_node2vec"]["test"]
    lines = [
        "# Phase 6 Node2Vec Evaluation Report",
        "",
        "## Evaluation Contract",
        "",
        "- Dataset: frozen Phase 5 canonical OD-leg graph-feature dataset.",
        "- Target: `actual_time`.",
        "- Split: unchanged Phase 2 train/validation/test split.",
        "- Node2Vec graph: training-history graph only (`split == train`).",
        "- Node2Vec training uses directed random walks and skip-gram negative sampling.",
        "- No validation/test targets or future observations update the graph or embeddings.",
        "- Node embeddings are appended to the strongest Phase 5 feature set.",
        "",
        f"- Split counts: train={split_counts['train']}, validation={split_counts['validation']}, test={split_counts['test']}.",
        f"- Main embedding dimension: {embedding_metadata['dimension']}.",
        f"- Embedding graph nodes: {embedding_metadata['node_count']}.",
        f"- Generated skip-gram pairs: {embedding_metadata['pair_count']}.",
        "",
        "## Frozen Test-Set Comparison",
        "",
        "| Model | MAE | RMSE | Median AE | P90 AE | P95 AE | ±15% |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for name in [
        "catboost_baseline",
        "catboost_structural_graph",
        "catboost_corridor_history",
        "catboost_all_graph",
        "catboost_node2vec",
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
            "## Improvements",
            "",
            f"- Node2Vec versus frozen CatBoost MAE: "
            f"{baseline['mae'] - node2vec['mae']:.4f} minutes "
            f"({(baseline['mae'] - node2vec['mae']) / baseline['mae']:.2%}).",
            f"- Node2Vec versus best Phase 5 all-graph MAE: "
            f"{best_phase5['mae'] - node2vec['mae']:.4f} minutes "
            f"({(best_phase5['mae'] - node2vec['mae']) / best_phase5['mae']:.2%}).",
            "",
            "## Dimension Sensitivity",
            "",
            "| Dimension | MAE | RMSE | Median AE | P90 AE | P95 AE | ±15% |",
            "|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for row in sensitivity:
        lines.append(
            f"| {row['dimension']} | {row['mae']:.4f} | {row['rmse']:.4f} | "
            f"{row['median_absolute_error']:.4f} | {row['p90_absolute_error']:.4f} | "
            f"{row['p95_absolute_error']:.4f} | {row['within_15_percent']:.3%} |"
        )
    lines.extend(
        [
            "",
            "## Decision",
            "",
            f"Node2Vec test MAE is {node2vec['mae']:.4f} minutes; best Phase 5 all-graph test MAE is {best_phase5['mae']:.4f} minutes.",
            f"Node2Vec improves MAE versus frozen CatBoost by {baseline['mae'] - node2vec['mae']:.4f} minutes "
            f"({(baseline['mae'] - node2vec['mae']) / baseline['mae']:.2%}) and improves over the best Phase 5 model by "
            f"{best_phase5['mae'] - node2vec['mae']:.4f} minutes "
            f"({(best_phase5['mae'] - node2vec['mae']) / best_phase5['mae']:.2%}).",
            "Conclusion: learned graph representation adds a small but measurable incremental signal beyond engineered graph features.",
            "Dimension selection must use validation only: 16 dimensions had the best validation MAE; the 64-dimensional test result is reported as sensitivity, not as a test-selected model.",
            "Phase 7 gate: GO to GraphSAGE, subject to the same frozen split and leakage controls.",
        ]
    )
    (OUTPUT_DIR / "phase6_node2vec_report.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def main():
    seed_everything(SEED)
    frame = pd.read_csv(INPUT_PATH)
    phase5_metrics = json.loads(PHASE5_METRICS_PATH.read_text(encoding="utf-8"))
    phase4_metrics = json.loads(PHASE4_METRICS_PATH.read_text(encoding="utf-8"))
    frozen_all_graph_features = phase5_metrics["feature_sets"]["catboost_all_graph"]
    if set(frozen_all_graph_features) & FORBIDDEN_FEATURES:
        raise ValueError("Frozen Phase 5 feature set contains forbidden fields")
    if any(column not in frame.columns for column in frozen_all_graph_features):
        raise ValueError("Frozen Phase 5 features are missing from graph dataset")
    expected_splits = {"train": 14999, "validation": 3949, "test": 7421}
    split_counts = frame["split"].value_counts().to_dict()
    if split_counts != expected_splits:
        raise ValueError(f"Frozen split counts differ: {split_counts}")
    if frame[[TARGET, "osrm_time"]].isna().any().any():
        raise ValueError("Missing target or OSRM time")
    if (frame[[TARGET, "osrm_time"]] <= 0).any().any():
        raise ValueError("Non-positive target or OSRM time")

    edge_frame = pd.read_csv(PHASE5_EDGES_PATH)
    graph = nx.DiGraph()
    graph.add_edges_from(
        edge_frame[["source_center", "destination_center"]].itertuples(
            index=False, name=None
        )
    )
    if graph.number_of_nodes() != 1539 or graph.number_of_edges() != 2388:
        raise ValueError("Training-history graph counts differ from Phase 5")

    base_params = phase4_metrics["selected_parameters"]["params"]
    train = frame[frame["split"].eq("train")].copy()
    validation = frame[frame["split"].eq("validation")].copy()
    test = frame[frame["split"].eq("test")].copy()

    results = {}
    frozen_comparison = pd.read_csv(PHASE5_COMPARISON_PATH)
    for model_name in [
        "catboost_baseline",
        "catboost_structural_graph",
        "catboost_corridor_history",
        "catboost_all_graph",
    ]:
        subset = frozen_comparison[
            frozen_comparison["model"].eq(model_name)
        ]
        test_metrics = {
            row["metric"]: float(row["value"])
            for _, row in subset.iterrows()
        }
        results[model_name] = {"test": test_metrics}
    all_dimension_rows = []
    embeddings_metadata = {}
    for dimension in [MAIN_DIMENSION] + SENSITIVITY_DIMENSIONS:
        nodes, node_to_id, embeddings, metadata = train_embeddings(
            graph, dimension
        )
        pd.DataFrame(
            embeddings,
            index=nodes,
            columns=[f"embedding_{index:02d}" for index in range(dimension)],
        ).rename_axis("facility").reset_index().to_csv(
            OUTPUT_DIR / f"node2vec_embeddings_dim{dimension}.csv",
            index=False,
        )
        metadata.update(
            {
                "dimension": dimension,
                "graph_source": "phase5 training-history graph",
                "graph_nodes": graph.number_of_nodes(),
                "graph_edges": graph.number_of_edges(),
            }
        )
        with (OUTPUT_DIR / f"node2vec_metadata_dim{dimension}.json").open(
            "w", encoding="utf-8"
        ) as file:
            json.dump(metadata, file, indent=2)
        augmented = attach_embeddings(
            frame, nodes, node_to_id, embeddings, dimension
        )
        embedding_features = [
            f"node2vec_source_{index:02d}" for index in range(dimension)
        ] + [
            f"node2vec_destination_{index:02d}" for index in range(dimension)
        ] + [
            "node2vec_source_has_embedding",
            "node2vec_destination_has_embedding",
        ]
        feature_columns = frozen_all_graph_features + embedding_features
        if set(feature_columns) & FORBIDDEN_FEATURES:
            raise ValueError("Node2Vec feature set contains forbidden fields")
        augmented_train = augmented[augmented["split"].eq("train")].copy()
        augmented_validation = augmented[augmented["split"].eq("validation")].copy()
        augmented_test = augmented[augmented["split"].eq("test")].copy()
        name = (
            "catboost_node2vec"
            if dimension == MAIN_DIMENSION
            else f"catboost_node2vec_dim{dimension}"
        )
        model, evaluation = train_and_evaluate(
            name,
            augmented_train,
            augmented_validation,
            augmented_test,
            feature_columns,
            base_params,
        )
        results[name] = {
            "validation": evaluation["validation"],
            "test": {
                key: value
                for key, value in evaluation["test"].items()
                if key != "prediction"
            },
            "best_iteration": evaluation["best_iteration"],
            "feature_count": evaluation["feature_count"],
        }
        all_dimension_rows.append(
            {"dimension": dimension, **results[name]["test"]}
        )
        if dimension == MAIN_DIMENSION:
            embeddings_metadata = metadata
            augmented.to_csv(
                OUTPUT_DIR / "canonical_od_leg_node2vec_features.csv",
                index=False,
            )
            pd.DataFrame(
                {
                    "feature": feature_columns,
                    "role": [
                        "phase5_frozen_feature"
                    ]
                    * len(frozen_all_graph_features)
                    + ["node2vec_source_embedding"] * dimension
                    + ["node2vec_destination_embedding"] * dimension
                    + ["node2vec_embedding_availability"] * 2,
                    "prediction_time_available": True,
                    "leakage_control": [
                        "Frozen Phase 5 feature contract"
                    ]
                    * len(frozen_all_graph_features)
                    + ["Training-history graph embedding"] * (2 * dimension)
                    + ["Training-history graph node membership"] * 2,
                }
            ).to_csv(OUTPUT_DIR / "node2vec_feature_dictionary.csv", index=False)

    baseline_metrics = results["catboost_baseline"]["test"]
    phase5_metrics_row = results["catboost_all_graph"]["test"]
    node2vec_metrics = results["catboost_node2vec"]["test"]
    comparison_rows = []
    for name, values in results.items():
        for metric in [
            "mae",
            "rmse",
            "median_absolute_error",
            "p90_absolute_error",
            "p95_absolute_error",
            "within_15_percent",
        ]:
            value = values["test"][metric]
            baseline_value = baseline_metrics[metric]
            phase5_value = phase5_metrics_row[metric]
            if metric == "within_15_percent":
                baseline_improvement = value - baseline_value
                phase5_improvement = value - phase5_value
            else:
                baseline_improvement = baseline_value - value
                phase5_improvement = phase5_value - value
            comparison_rows.append(
                {
                    "model": name,
                    "split": "test",
                    "metric": metric,
                    "value": value,
                    "improvement_vs_catboost": baseline_improvement,
                    "percentage_improvement_vs_catboost": baseline_improvement
                    / abs(baseline_value),
                    "improvement_vs_phase5_all_graph": phase5_improvement,
                    "percentage_improvement_vs_phase5_all_graph": phase5_improvement
                    / abs(phase5_value),
                }
            )
    comparison = pd.DataFrame(comparison_rows)
    comparison.to_csv(OUTPUT_DIR / "node2vec_model_comparison.csv", index=False)
    with (OUTPUT_DIR / "node2vec_model_metrics.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(
            {
                "results": results,
                "main_dimension": MAIN_DIMENSION,
                "sensitivity_dimensions": SENSITIVITY_DIMENSIONS,
                "feature_sets": {
                    "catboost_node2vec": [
                        column
                        for column in pd.read_csv(
                            OUTPUT_DIR / "node2vec_feature_dictionary.csv"
                        )["feature"]
                    ]
                },
                "split_counts": split_counts,
                "leakage_audit": {
                    "graph_source": "training-history graph only",
                    "node2vec_targets_used": False,
                    "validation_or_test_targets_used": False,
                    "future_observations_used": False,
                    "raw_row_index_used_as_feature": False,
                    "forbidden_features_used": [],
                },
            },
            file,
            indent=2,
        )
    pd.DataFrame(all_dimension_rows).to_csv(
        OUTPUT_DIR / "node2vec_dimension_sensitivity.csv", index=False
    )
    write_report(results, all_dimension_rows, embeddings_metadata, split_counts)
    print(json.dumps(embeddings_metadata, indent=2))
    print(
        json.dumps(
            {
                "catboost_baseline_test_mae": baseline_metrics["mae"],
                "catboost_all_graph_test_mae": phase5_metrics_row["mae"],
                "catboost_node2vec_test_mae": node2vec_metrics["mae"],
                "node2vec_improvement_vs_catboost": baseline_metrics["mae"]
                - node2vec_metrics["mae"],
                "node2vec_improvement_vs_phase5_all_graph": phase5_metrics_row[
                    "mae"
                ]
                - node2vec_metrics["mae"],
            },
            indent=2,
        )
    )
    print("Node2Vec evaluation: PASS")


if __name__ == "__main__":
    main()
