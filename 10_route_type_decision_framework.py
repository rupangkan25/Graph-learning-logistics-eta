import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch


PROJECT_DIR = Path(__file__).resolve().parent
INPUT_PATH = PROJECT_DIR / "phase5_outputs" / "canonical_od_leg_graph_features.csv"
PHASE5_EDGES_PATH = PROJECT_DIR / "phase5_outputs" / "graph_edges_training_history.csv"
PHASE5_NODES_PATH = PROJECT_DIR / "phase5_outputs" / "graph_nodes_full.csv"
GRAPHsage_SCRIPT = PROJECT_DIR / "07_graphsage.py"
GRAPHsage_CHECKPOINT = PROJECT_DIR / "phase7_outputs" / "graphsage_actual_time.pt"
OUTPUT_DIR = PROJECT_DIR / "phase10_outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

TARGET = "actual_time"
OSRM = "osrm_time"
ROUTE = "route_type"
FTL = "FTL"
CARTING = "Carting"
SEED = 42
BOOTSTRAPS = 5000
MIN_ROUTE_OBS_FOR_PAIR = 1
MIN_PAIR_COUNT_STRONG = 10
MIN_PAIR_COUNT_MODERATE = 5
PREDICTED_TIME_MARGIN_MINUTES = 5.0


def load_graphsage_module():
    spec = importlib.util.spec_from_file_location("phase7_graphsage", GRAPHsage_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_graphsage_predictor(frame):
    sage = load_graphsage_module()
    checkpoint = torch.load(GRAPHsage_CHECKPOINT, map_location="cpu", weights_only=False)
    edges = pd.read_csv(PHASE5_EDGES_PATH)
    nodes = pd.read_csv(PHASE5_NODES_PATH)
    graph_inputs = sage.make_graph_inputs(edges, nodes)
    graph_inputs["node_features"] = graph_inputs["node_features"].contiguous()
    graph_inputs["node_features"] = torch.cat(
        [graph_inputs["node_features"], torch.zeros((1, 4), dtype=torch.float32)],
        dim=0,
    )
    graph_inputs["incoming_degree"] = torch.cat(
        [graph_inputs["incoming_degree"], torch.ones(1)]
    )
    graph_inputs["outgoing_degree"] = torch.cat(
        [graph_inputs["outgoing_degree"], torch.ones(1)]
    )
    parameters = checkpoint["selected_parameters"]
    category_maps = checkpoint["category_maps"]
    category_sizes = [len(category_maps[column]) + 1 for column in sage.CAT_COLUMNS]
    model = sage.GraphSAGERegressor(
        node_input_dim=4,
        numeric_dim=len(checkpoint["numeric_columns"]),
        category_sizes=category_sizes,
        hidden_dim=parameters["hidden_dim"],
        dropout=parameters["dropout"],
    )
    model.load_state_dict(checkpoint["model_state_dict"])
    model.eval()

    def predict(rows):
        encoded = sage.encode_rows(
            rows,
            graph_inputs,
            checkpoint["numeric_columns"],
            pd.Series(checkpoint["numeric_mean"]),
            pd.Series(checkpoint["numeric_std"]),
            category_maps,
        )
        return sage.run_prediction(model, graph_inputs, encoded)

    return predict


def bootstrap_mean_ci(values, seed=SEED, n_bootstraps=BOOTSTRAPS):
    values = np.asarray(values, dtype=float)
    rng = np.random.default_rng(seed)
    draws = rng.choice(values, size=(n_bootstraps, len(values)), replace=True).mean(axis=1)
    return {
        "mean": float(values.mean()),
        "lower_95": float(np.percentile(draws, 2.5)),
        "upper_95": float(np.percentile(draws, 97.5)),
        "lower_90": float(np.percentile(draws, 5.0)),
        "upper_90": float(np.percentile(draws, 95.0)),
    }


def route_summary(frame):
    data = frame[frame[ROUTE].isin([FTL, CARTING])].copy()
    grouped = (
        data.groupby(["source_center", "destination_center", ROUTE], as_index=False)
        .agg(
            n=(TARGET, "size"),
            mean_actual_time=(TARGET, "mean"),
            median_actual_time=(TARGET, "median"),
            p90_actual_time=(TARGET, lambda x: float(np.percentile(x, 90))),
            mean_osrm_time=(OSRM, "mean"),
            mean_osrm_distance=("osrm_distance", "mean"),
        )
    )
    pairs = []
    for (source, destination), group in grouped.groupby(
        ["source_center", "destination_center"]
    ):
        by_type = group.set_index(ROUTE)
        if FTL not in by_type.index or CARTING not in by_type.index:
            continue
        ftl = by_type.loc[FTL]
        carting = by_type.loc[CARTING]
        pairs.append(
            {
                "source_center": source,
                "destination_center": destination,
                "ftl_n": int(ftl["n"]),
                "carting_n": int(carting["n"]),
                "total_n": int(ftl["n"] + carting["n"]),
                "ftl_mean_actual_time": float(ftl["mean_actual_time"]),
                "carting_mean_actual_time": float(carting["mean_actual_time"]),
                "observed_difference_ftl_minus_carting_minutes": float(
                    ftl["mean_actual_time"] - carting["mean_actual_time"]
                ),
                "ftl_median_actual_time": float(ftl["median_actual_time"]),
                "carting_median_actual_time": float(carting["median_actual_time"]),
                "ftl_mean_osrm_time": float(ftl["mean_osrm_time"]),
                "carting_mean_osrm_time": float(carting["mean_osrm_time"]),
                "mean_osrm_distance": float(
                    np.average(
                        [ftl["mean_osrm_distance"], carting["mean_osrm_distance"]],
                        weights=[ftl["n"], carting["n"]],
                    )
                ),
            }
        )
    return pd.DataFrame(pairs).sort_values(
        ["total_n", "source_center", "destination_center"], ascending=[False, True, True]
    )


def add_model_counterfactuals(frame, predict):
    data = frame.copy()
    data["model_prediction_observed_route"] = predict(data)
    ftl_rows = data.copy()
    carting_rows = data.copy()
    ftl_rows[ROUTE] = FTL
    carting_rows[ROUTE] = CARTING
    data["model_prediction_if_ftl"] = predict(ftl_rows)
    data["model_prediction_if_carting"] = predict(carting_rows)
    data["predicted_difference_ftl_minus_carting_minutes"] = (
        data["model_prediction_if_ftl"] - data["model_prediction_if_carting"]
    )
    return data


def evidence_strength(pair_count, lower_95, upper_95, lower_90, upper_90):
    if pair_count >= MIN_PAIR_COUNT_STRONG and (lower_95 > 0 or upper_95 < 0):
        return "strong"
    if pair_count >= MIN_PAIR_COUNT_MODERATE and (lower_90 > 0 or upper_90 < 0):
        return "moderate"
    return "insufficient"


def decision_from_pair(row):
    observed = row["observed_difference_ftl_minus_carting_minutes"]
    predicted = row["predicted_difference_ftl_minus_carting_minutes"]
    if row["ftl_n"] < MIN_ROUTE_OBS_FOR_PAIR or row["carting_n"] < MIN_ROUTE_OBS_FOR_PAIR:
        return "No confident recommendation"
    if abs(predicted) < PREDICTED_TIME_MARGIN_MINUTES:
        return "No confident recommendation"
    if row["evidence_strength"] == "insufficient":
        return "No confident recommendation"
    if np.sign(observed) != np.sign(predicted):
        return "No confident recommendation"
    return "FTL" if predicted < 0 else "Carting"


def main():
    frame = pd.read_csv(INPUT_PATH)
    if frame[TARGET].isna().any() or frame[OSRM].isna().any():
        raise ValueError("Target or OSRM values are missing")
    if set(frame[ROUTE].dropna().unique()) - {FTL, CARTING}:
        raise ValueError("Unexpected route type values found")

    pairs = route_summary(frame)
    if len(pairs) != 23:
        raise ValueError(f"Expected 23 matched OD pairs, found {len(pairs)}")

    pair_ci = bootstrap_mean_ci(
        pairs["observed_difference_ftl_minus_carting_minutes"].to_numpy()
    )
    route_totals = (
        frame.groupby(ROUTE)[TARGET]
        .agg(["count", "mean", "median"])
        .rename(columns={"count": "n", "mean": "mean_actual_time", "median": "median_actual_time"})
    )
    weighted_difference = float(
        route_totals.loc[FTL, "mean_actual_time"]
        - route_totals.loc[CARTING, "mean_actual_time"]
    )

    predict = load_graphsage_predictor(frame)
    scored = add_model_counterfactuals(frame, predict)
    modeled_pairs = (
        scored[scored[ROUTE].isin([FTL, CARTING])]
        .groupby(["source_center", "destination_center"], as_index=False)
        .agg(
            predicted_difference_ftl_minus_carting_minutes=(
                "predicted_difference_ftl_minus_carting_minutes",
                "mean",
            ),
            predicted_ftl_time=("model_prediction_if_ftl", "mean"),
            predicted_carting_time=("model_prediction_if_carting", "mean"),
            graph_risk_source_betweenness=("graph_source_betweenness", "first"),
            graph_risk_destination_betweenness=(
                "graph_destination_betweenness",
                "first",
            ),
            graph_source_in_degree=("graph_source_in_degree", "first"),
            graph_source_out_degree=("graph_source_out_degree", "first"),
            graph_destination_in_degree=("graph_destination_in_degree", "first"),
            graph_destination_out_degree=("graph_destination_out_degree", "first"),
        )
    )
    decisions = pairs.merge(
        modeled_pairs, on=["source_center", "destination_center"], how="left"
    )
    decisions["evidence_strength"] = evidence_strength(
        len(pairs),
        pair_ci["lower_95"],
        pair_ci["upper_95"],
        pair_ci["lower_90"],
        pair_ci["upper_90"],
    )
    decisions["decision"] = decisions.apply(decision_from_pair, axis=1)
    decisions["predicted_time_difference_minutes"] = decisions[
        "predicted_difference_ftl_minus_carting_minutes"
    ]
    decisions["predicted_faster_route"] = np.where(
        decisions["predicted_time_difference_minutes"] < 0, FTL, CARTING
    )
    decisions["decision_basis"] = (
        "GraphSAGE counterfactual route-type contrast; observational matched-OD "
        "direction agreement required; graph fields are risk context, not causal evidence"
    )

    route_type_comparison = pd.DataFrame(
        [
            {
                "comparison": "all observations, volume-weighted",
                "ftl_n": int(route_totals.loc[FTL, "n"]),
                "carting_n": int(route_totals.loc[CARTING, "n"]),
                "ftl_mean_actual_time": float(route_totals.loc[FTL, "mean_actual_time"]),
                "carting_mean_actual_time": float(
                    route_totals.loc[CARTING, "mean_actual_time"]
                ),
                "difference_ftl_minus_carting_minutes": weighted_difference,
                "evidence": "descriptive only; confounded by OD mix",
            },
            {
                "comparison": "matched OD pairs, equal-pair-weighted",
                "ftl_n": int(pairs["ftl_n"].sum()),
                "carting_n": int(pairs["carting_n"].sum()),
                "ftl_mean_actual_time": float(pairs["ftl_mean_actual_time"].mean()),
                "carting_mean_actual_time": float(
                    pairs["carting_mean_actual_time"].mean()
                ),
                "difference_ftl_minus_carting_minutes": float(pair_ci["mean"]),
                "evidence": "observational; uncertainty bootstrapped across 23 OD pairs",
            },
        ]
    )

    overall_predicted = {
        "predicted_ftl_time_mean": float(
            scored["model_prediction_if_ftl"].mean()
        ),
        "predicted_carting_time_mean": float(
            scored["model_prediction_if_carting"].mean()
        ),
        "predicted_difference_ftl_minus_carting_minutes": float(
            scored["predicted_difference_ftl_minus_carting_minutes"].mean()
        ),
        "predicted_faster_route": (
            FTL
            if scored["predicted_difference_ftl_minus_carting_minutes"].mean() < 0
            else CARTING
        ),
        "model": "Phase 7 selected GraphSAGE",
        "model_derived": True,
    }
    overall_framework = {
        "decision": "No confident recommendation",
        "predicted_time_difference_minutes": overall_predicted[
            "predicted_difference_ftl_minus_carting_minutes"
        ],
        "evidence_strength": pair_ci and decisions["evidence_strength"].iloc[0],
        "reason": (
            "Only 23 matched OD pairs; pair-level evidence is observational and "
            "does not establish a causal route-type preference"
        ),
    }

    route_type_comparison.to_csv(
        OUTPUT_DIR / "route_type_comparison.csv", index=False
    )
    pairs.to_csv(OUTPUT_DIR / "matched_od_route_type_analysis.csv", index=False)
    decisions.to_csv(OUTPUT_DIR / "route_type_decision_framework.csv", index=False)
    scored[
        [
            "od_leg_id",
            "split",
            ROUTE,
            "source_center",
            "destination_center",
            TARGET,
            OSRM,
            "model_prediction_observed_route",
            "model_prediction_if_ftl",
            "model_prediction_if_carting",
            "predicted_difference_ftl_minus_carting_minutes",
        ]
    ].to_csv(OUTPUT_DIR / "route_type_model_predictions.csv", index=False)

    uncertainty = pd.DataFrame(
        [
            {
                "item": "matched OD evidence",
                "value": len(pairs),
                "uncertainty": "bootstrap 95% CI across matched OD-pair mean differences",
                "classification": "observed",
            },
            {
                "item": "equal-pair-weighted observed difference FTL minus Carting",
                "value": pair_ci["mean"],
                "uncertainty": f"{pair_ci['lower_95']:.4f} to {pair_ci['upper_95']:.4f} minutes (95% CI)",
                "classification": "observed",
            },
            {
                "item": "route-type counterfactual contrast",
                "value": overall_predicted[
                    "predicted_difference_ftl_minus_carting_minutes"
                ],
                "uncertainty": "model-derived; inherits GraphSAGE model and feature assumptions",
                "classification": "model-derived",
            },
            {
                "item": "decision margin",
                "value": PREDICTED_TIME_MARGIN_MINUTES,
                "uncertainty": "rule threshold, not statistically estimated",
                "classification": "scenario/decision assumption",
            },
        ]
    )
    uncertainty.to_csv(OUTPUT_DIR / "route_type_uncertainty.csv", index=False)

    metadata = {
        "phase": 10,
        "matched_od_pairs": int(len(pairs)),
        "route_counts": {
            FTL: int(route_totals.loc[FTL, "n"]),
            CARTING: int(route_totals.loc[CARTING, "n"]),
        },
        "observed_matched_difference": pair_ci,
        "volume_weighted_difference_ftl_minus_carting_minutes": weighted_difference,
        "model": "Phase 7 selected GraphSAGE",
        "model_derived_estimates_used": True,
        "model_prediction_contract": "same frozen graph features; route_type toggled counterfactually",
        "decision_margin_minutes": PREDICTED_TIME_MARGIN_MINUTES,
        "conclusion": (
            "No causal FTL or Carting preference can be established; use the framework "
            "as decision support only when matched evidence and model direction agree."
        ),
        "overall_framework": overall_framework,
    }
    (OUTPUT_DIR / "phase10_metadata.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )

    report_lines = [
        "# Phase 10 FTL vs Carting Decision Framework",
        "",
        "## Scope and Contract",
        "",
        "- Target: `actual_time`.",
        "- Matched evidence: same `source_center -> destination_center` OD pairs with both FTL and Carting observations.",
        "- Model-derived estimates: the frozen Phase 7 GraphSAGE model, with `route_type` toggled while other frozen prediction-time fields are held fixed.",
        "- Graph fields are risk context only. They do not establish that network position causes route-type differences.",
        "- No transportation cost, capacity, revenue, or SLA fields are available.",
        "",
        "## Route-Type Counts",
        "",
        f"- FTL observations: {int(route_totals.loc[FTL, 'n']):,}.",
        f"- Carting observations: {int(route_totals.loc[CARTING, 'n']):,}.",
        f"- Matched same-OD pairs: {len(pairs)}.",
        "",
        "## Observed Matched-OD Evidence",
        "",
        f"- Equal-pair-weighted observed difference, FTL minus Carting: {pair_ci['mean']:.4f} minutes.",
        f"- Bootstrap 95% CI: {pair_ci['lower_95']:.4f} to {pair_ci['upper_95']:.4f} minutes.",
        f"- Bootstrap 90% CI: {pair_ci['lower_90']:.4f} to {pair_ci['upper_90']:.4f} minutes.",
        "- Positive values mean FTL was slower on average within the matched OD pair; negative values mean FTL was faster.",
        "- The matched sample is small and highly unbalanced within many OD pairs, so this is descriptive evidence rather than a causal estimate.",
        "",
        "## Decision Rules",
        "",
        f"1. Require both route types to be observed for the OD pair.",
        f"2. Require the model-predicted difference to exceed {PREDICTED_TIME_MARGIN_MINUTES:.1f} minutes in absolute value.",
        "3. Require the observed matched-OD direction and model direction to agree.",
        f"4. Label evidence strong only when at least {MIN_PAIR_COUNT_STRONG} matched OD pairs support a non-zero 95% interval; moderate requires at least {MIN_PAIR_COUNT_MODERATE} pairs and a non-zero 90% interval.",
        "5. Otherwise return `No confident recommendation`.",
        "",
        "## Overall Framework Output",
        "",
        f"- Decision: `{overall_framework['decision']}`.",
        f"- Model-derived FTL minus Carting difference: {overall_predicted['predicted_difference_ftl_minus_carting_minutes']:.4f} minutes.",
        f"- Model-derived faster route: `{overall_predicted['predicted_faster_route']}`.",
        f"- Evidence strength: `{overall_framework['evidence_strength']}`.",
        "",
        "The overall output is intentionally `No confident recommendation`: the available matched evidence is too limited to justify a route-type preference, even though the GraphSAGE counterfactual produces a time contrast.",
        "",
        "## What Can Be Concluded",
        "",
        "- FTL and Carting have different observed time distributions.",
        "- Same-OD comparison is possible for 23 OD pairs.",
        "- A model can produce a conditional time trade-off by toggling route type while holding the frozen feature context fixed.",
        "- Graph position can be shown as a risk/context signal in the decision output.",
        "",
        "## What Cannot Be Concluded",
        "",
        "- The observed FTL-versus-Carting difference is not a causal route-type effect.",
        "- The data do not support a universal FTL or Carting preference.",
        "- Graph risk does not prove that a route type causes delay or that switching route type will remove it.",
        "- Monetary optimization cannot be performed without route cost, fuel/toll, capacity, service-level, and shipment-value inputs.",
        "",
        "## Required Inputs for Time-Cost Optimization",
        "",
        "- Per-route transportation cost, fuel, toll, and carrier charges.",
        "- Capacity and availability constraints.",
        "- Shipment class, weight, volume, and service commitments.",
        "- Route-type assignment feasibility and switching cost.",
        "- Validated causal or experimental route-type performance estimates.",
        "",
        "## Recommendation",
        "",
        "Use `No confident recommendation` as the default for this dataset. Use FTL or Carting only for an OD pair where matched evidence is adequate, the GraphSAGE predicted time difference is operationally material, and both directions agree. Validate any route-type change with a matched or randomized operational pilot.",
    ]
    (OUTPUT_DIR / "phase10_route_type_decision_report.md").write_text(
        "\n".join(report_lines) + "\n", encoding="utf-8"
    )
    print("Phase 10 route-type analysis: PASS")
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()
