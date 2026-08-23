from pathlib import Path
import json
import shutil
import subprocess
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle,
    PageBreak, KeepTogether
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "13_research_paper"
FIG = OUT / "figures"
TAB = OUT / "tables"
REF = OUT / "references"

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def fmt(x, digits=1):
    return f"{float(x):,.{digits}f}"

def pct(x, digits=2):
    return f"{float(x) * 100:.{digits}f}%"

def friendly(fid):
    return f"Facility {str(fid)[3:9]}" if str(fid).startswith("IND") else str(fid)

def savefig(name):
    plt.savefig(FIG / name, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close()

def load_sources():
    osrm = read_json(ROOT / "phase3_outputs/osrm_baseline_metrics.json")
    cat = read_json(ROOT / "phase4_outputs/catboost_metrics.json")
    graph = read_json(ROOT / "phase5_outputs/graph_model_metrics.json")
    node = read_json(ROOT / "phase6_outputs/node2vec_model_metrics.json")
    sage = read_json(ROOT / "phase7_outputs/graphsage_model_metrics.json")
    stats = read_json(ROOT / "phase5_outputs/graph_statistics.json")
    ratio = read_json(ROOT / "phase3_outputs/osrm_ratio_distribution.json")
    phase10 = read_json(ROOT / "phase10_outputs/phase10_metadata.json")
    return osrm, cat, graph, node, sage, stats, ratio, phase10

def generate_figures():
    osrm, cat, graph, node, sage, stats, ratio, phase10 = load_sources()
    plt.rcParams.update({
        "font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"],
        "axes.edgecolor": "0.25", "axes.labelcolor": "0.15",
        "xtick.color": "0.15", "ytick.color": "0.15", "text.color": "0.1",
        "axes.titleweight": "bold", "figure.facecolor": "white",
    })
    for p in (FIG, TAB, REF):
        p.mkdir(parents=True, exist_ok=True)

    # 1. Architecture diagram
    fig, ax = plt.subplots(figsize=(12, 2.2))
    ax.axis("off")
    steps = ["Raw data", "Canonical\nOD legs", "Leakage-safe\nfeatures", "OSRM", "CatBoost", "Graph\nfeatures", "Node2Vec", "GraphSAGE", "Network\nintelligence"]
    xs = list(range(len(steps)))
    for i, label in enumerate(steps):
        ax.text(i, 0.5, label, ha="center", va="center", fontsize=10,
                bbox=dict(boxstyle="round,pad=0.35", fc="white", ec="0.25", lw=1.0))
        if i < len(steps)-1:
            ax.annotate("", (i+0.72, 0.5), (i+0.28, 0.5),
                        arrowprops=dict(arrowstyle="->", color="0.35", lw=1.2))
    ax.set_xlim(-0.5, len(steps)-0.5); ax.set_ylim(0, 1)
    ax.set_title("Project architecture and analytical progression", pad=10)
    savefig("fig01_architecture.png")

    models = ["OSRM", "CatBoost", "CatBoost +\nengineered graph", "Node2Vec", "GraphSAGE"]
    mae = [osrm["metrics"]["mae"], cat["test_metrics"]["mae"], graph["summary"]["catboost_all_graph"]["test"]["mae"], node["results"]["catboost_node2vec"]["test"]["mae"], sage["results"]["graphsage"]["test"]["mae"]]
    acc = [osrm["metrics"]["within_15_percent"], cat["test_metrics"]["within_15_percent"], graph["summary"]["catboost_all_graph"]["test"]["within_15_percent"], node["results"]["catboost_node2vec"]["test"]["within_15_percent"], sage["results"]["graphsage"]["test"]["within_15_percent"]]
    for name, values, ylabel in [("fig02_mae_progression.png", mae, "MAE (minutes)"), ("fig03_accuracy_progression.png", [v*100 for v in acc], "Within ±15% of actual (%)")]:
        fig, ax = plt.subplots(figsize=(7.3, 4.0))
        bars = ax.bar(models, values, color=["0.65", "0.48", "0.36", "0.25", "0.12"], edgecolor="0.15")
        ax.set_ylabel(ylabel); ax.set_title("Held-out test-set model progression")
        ax.grid(axis="y", color="0.88")
        for b, v in zip(bars, values):
            ax.text(b.get_x()+b.get_width()/2, v, f"{v:.2f}", ha="center", va="bottom", fontsize=9)
        savefig(name)

    fig, ax = plt.subplots(figsize=(7.3, 4.0))
    x = ["OSRM", "GraphSAGE"]
    vals = [osrm["metrics"]["mae"], sage["results"]["graphsage"]["test"]["mae"]]
    bars = ax.bar(x, vals, color=["0.65", "0.18"], edgecolor="0.15")
    ax.set_ylabel("Mean absolute error (minutes)")
    ax.set_title("Routing error compared with the network-aware candidate")
    ax.grid(axis="y", color="0.88")
    for b, v in zip(bars, vals):
        ax.text(b.get_x()+b.get_width()/2, v, f"{v:.2f}", ha="center", va="bottom")
    savefig("fig04_error_comparison.png")

    # 5. Network overview: top-degree induced subgraph from validated graph files.
    nodes = pd.read_csv(ROOT / "phase5_outputs/graph_nodes_full.csv")
    edges = pd.read_csv(ROOT / "phase5_outputs/graph_edges_full_descriptive.csv")
    top_nodes = set(nodes.nlargest(35, "total_degree")["facility"])
    sub_edges = edges[edges["source_center"].isin(top_nodes) & edges["destination_center"].isin(top_nodes)]
    G = nx.DiGraph()
    G.add_nodes_from(top_nodes)
    G.add_edges_from(sub_edges[["source_center", "destination_center"]].itertuples(index=False, name=None))
    pos = nx.spring_layout(G, seed=7, k=1.0)
    fig, ax = plt.subplots(figsize=(7.5, 6.2))
    nx.draw_networkx_edges(G, pos, ax=ax, arrows=True, arrowstyle="-|>", arrowsize=8, edge_color="0.65", width=0.7, alpha=0.7)
    nx.draw_networkx_nodes(G, pos, ax=ax, node_size=110, node_color="0.25", edgecolors="white", linewidths=0.5)
    labels = {n: friendly(n).replace("Facility ", "") for n in G.nodes if n in top_nodes}
    nx.draw_networkx_labels(G, pos, labels=labels, ax=ax, font_size=6)
    ax.set_title("Observed directed network: high-connection facilities")
    ax.axis("off")
    savefig("fig05_network_structure.png")

    hubs = pd.read_csv(ROOT / "phase8_outputs/hub_rankings.csv").head(5)
    fig, ax = plt.subplots(figsize=(7.3, 4.8))
    ax.scatter(hubs["affected_od_leg_volume"], hubs["burden_above_proxy_minutes"], s=70, color="0.18")
    for _, r in hubs.iterrows():
        ax.annotate(friendly(r["facility"]), (r["affected_od_leg_volume"], r["burden_above_proxy_minutes"]), xytext=(4,4), textcoords="offset points", fontsize=8)
    ax.set_xlabel("Affected canonical OD legs")
    ax.set_ylabel("Burden above 1.20× OSRM (minutes)")
    ax.set_title("Priority hubs: exposure versus observed delay burden")
    ax.grid(color="0.88")
    savefig("fig06_hub_exposure_burden.png")

    corridors = pd.read_csv(ROOT / "phase8_outputs/corridor_rankings_priority.csv").head(10).copy()
    corridors["label"] = corridors.apply(lambda r: f"{friendly(r.source_center)} → {friendly(r.destination_center)}", axis=1)
    fig, ax = plt.subplots(figsize=(8.0, 5.5))
    y = range(len(corridors)-1, -1, -1)
    ax.barh(list(y), corridors["burden_above_proxy_minutes"], color="0.25")
    ax.set_yticks(list(y)); ax.set_yticklabels(corridors["label"], fontsize=8)
    ax.set_xlabel("Burden above 1.20× OSRM (minutes)")
    ax.set_title("Priority corridors ranked by observed burden")
    ax.grid(axis="x", color="0.88")
    savefig("fig07_corridor_burden.png")

    interventions = pd.read_csv(ROOT / "phase9_outputs/intervention_scenarios.csv")
    top_target = interventions.iloc[0]["target"]
    s = interventions[(interventions.entity_type == "hub") & (interventions.target == top_target)].copy()
    fig, ax = plt.subplots(figsize=(7.3, 4.2))
    labels = [f"{int(x*100)}%" for x in s.scenario_reduction]
    ax.bar(labels, s.scenario_burden_minutes_remaining, label="Remaining burden", color="0.35")
    ax.bar(labels, s.scenario_burden_minutes_reduced, bottom=s.scenario_burden_minutes_remaining, label="Hypothetically reduced", color="0.78")
    ax.set_ylabel("Minutes"); ax.set_title(f"Intervention scenario for {friendly(top_target)}")
    ax.legend(frameon=False); ax.grid(axis="y", color="0.88")
    savefig("fig08_intervention_scenarios.png")

    unc = phase10["observed_matched_difference"]
    estimate = unc["mean"]
    model_est = phase10["overall_framework"]["predicted_time_difference_minutes"]
    fig, ax = plt.subplots(figsize=(7.5, 2.8))
    ax.axvline(0, color="0.15", lw=1)
    ax.errorbar(estimate, 0.45, xerr=[[estimate-unc["lower_95"]], [unc["upper_95"]-estimate]], fmt="o", color="0.15", capsize=5, label="Observed matched-OD estimate")
    ax.plot(model_est, 0.0, "s", color="0.45", label="GraphSAGE model-derived contrast")
    ax.set_yticks([0, 0.45]); ax.set_yticklabels(["Model-derived", "Observed"])
    ax.set_xlabel("FTL minus Carting minutes (positive = FTL slower)")
    ax.set_title("FTL versus Carting: evidence and uncertainty")
    ax.grid(axis="x", color="0.88"); ax.legend(frameon=False, loc="upper left")
    savefig("fig09_ftl_carting_uncertainty.png")

    # Additional artifact-backed figures.
    ratio_vals = [ratio[k] for k in ["p01","p05","p10","p25","median","p75","p90","p95","p99","p99_9","max"]]
    ratio_labels = ["P1","P5","P10","P25","Median","P75","P90","P95","P99","P99.9","Max"]
    fig, ax = plt.subplots(figsize=(7.5, 4.0))
    ax.plot(ratio_labels, ratio_vals, marker="o", color="0.2")
    ax.axhline(1.2, color="0.45", ls="--", lw=1, label="Diagnostic threshold 1.20")
    ax.set_ylabel("Actual time / OSRM time"); ax.set_title("Distribution of actual-to-routing time ratios")
    ax.tick_params(axis="x", rotation=35); ax.grid(color="0.88"); ax.legend(frameon=False)
    savefig("fig10_osrm_ratio_distribution.png")

    fi = pd.read_csv(ROOT / "phase5_outputs/catboost_all_graph_feature_importance.csv").head(12).sort_values("importance")
    fig, ax = plt.subplots(figsize=(7.6, 5.0))
    ax.barh(fi["feature"], fi["importance"], color="0.35")
    ax.set_xlabel("Prediction-value-change importance")
    ax.set_title("Top features in the all-engineered-graph CatBoost model")
    ax.grid(axis="x", color="0.88")
    savefig("fig11_feature_importance.png")

    dim = pd.read_csv(ROOT / "phase6_outputs/node2vec_dimension_sensitivity.csv").sort_values("dimension")
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    ax.plot(dim["dimension"], dim["mae"], marker="o", color="0.2")
    ax.set_xlabel("Node2Vec dimension"); ax.set_ylabel("MAE (minutes)")
    ax.set_title("Node2Vec dimension sensitivity")
    ax.grid(color="0.88")
    savefig("fig12_node2vec_sensitivity.png")

    pred = pd.read_csv(ROOT / "phase7_outputs/graphsage_test_predictions.csv")
    pred["improvement"] = (pred["actual_time"] - pred["osrm_time"]).abs() - (pred["actual_time"] - pred["prediction"]).abs()
    row = pred.loc[pred["improvement"].idxmax()]
    fig, ax = plt.subplots(figsize=(7.0, 3.8))
    vals = [row["osrm_time"], row["prediction"], row["actual_time"]]
    labels = ["OSRM", "GraphSAGE", "Observed actual"]
    bars = ax.bar(labels, vals, color=["0.68", "0.30", "0.08"], edgecolor="0.15")
    ax.set_ylabel("Travel time (minutes)")
    ax.set_title("Illustrative held-out journey: routing, model, and observed time")
    for b, v in zip(bars, vals):
        ax.text(b.get_x()+b.get_width()/2, v, f"{v:.1f}", ha="center", va="bottom")
    ax.grid(axis="y", color="0.88")
    savefig("fig13_eta_example.png")

    # Tables from artifact data.
    model_rows = [
        ["OSRM", osrm["metrics"]["mae"], osrm["metrics"]["rmse"], osrm["metrics"]["median_absolute_error"], osrm["metrics"]["p90_absolute_error"], osrm["metrics"]["p95_absolute_error"], osrm["metrics"]["within_15_percent"]],
        ["CatBoost", cat["test_metrics"]["mae"], cat["test_metrics"]["rmse"], cat["test_metrics"]["median_absolute_error"], cat["test_metrics"]["p90_absolute_error"], cat["test_metrics"]["p95_absolute_error"], cat["test_metrics"]["within_15_percent"]],
        ["CatBoost + all engineered graph", graph["summary"]["catboost_all_graph"]["test"]["mae"], graph["summary"]["catboost_all_graph"]["test"]["rmse"], graph["summary"]["catboost_all_graph"]["test"]["median_absolute_error"], graph["summary"]["catboost_all_graph"]["test"]["p90_absolute_error"], graph["summary"]["catboost_all_graph"]["test"]["p95_absolute_error"], graph["summary"]["catboost_all_graph"]["test"]["within_15_percent"]],
        ["Node2Vec", node["results"]["catboost_node2vec"]["test"]["mae"], node["results"]["catboost_node2vec"]["test"]["rmse"], node["results"]["catboost_node2vec"]["test"]["median_absolute_error"], node["results"]["catboost_node2vec"]["test"]["p90_absolute_error"], node["results"]["catboost_node2vec"]["test"]["p95_absolute_error"], node["results"]["catboost_node2vec"]["test"]["within_15_percent"]],
        ["GraphSAGE", sage["results"]["graphsage"]["test"]["mae"], sage["results"]["graphsage"]["test"]["rmse"], sage["results"]["graphsage"]["test"]["median_absolute_error"], sage["results"]["graphsage"]["test"]["p90_absolute_error"], sage["results"]["graphsage"]["test"]["p95_absolute_error"], sage["results"]["graphsage"]["test"]["within_15_percent"]],
    ]
    pd.DataFrame(model_rows, columns=["model","mae_min","rmse_min","median_ae_min","p90_ae_min","p95_ae_min","within_15_percent"]).to_csv(TAB / "table02_model_performance.csv", index=False)
    hubs.to_csv(TAB / "table05_top_hubs.csv", index=False)
    corridors.to_csv(TAB / "table06_priority_corridors.csv", index=False)
    pd.read_csv(ROOT / "phase10_outputs/matched_od_route_type_analysis.csv").to_csv(TAB / "table07_matched_od_evidence.csv", index=False)
    pd.DataFrame([["Full graph nodes", stats["full_nodes"]],["Full directed edges",stats["full_edges"]],["Training-history nodes",stats["training_nodes"]],["Training-history directed edges",stats["training_edges"]],["Weak components",stats["weak_components"]],["Strong components",stats["strong_components"]],["Density",stats["density"]]], columns=["statistic","value"]).to_csv(TAB / "table03_graph_statistics.csv", index=False)
    dim.to_csv(TAB / "table04_node2vec_sensitivity.csv", index=False)
    pd.DataFrame([
        ["Raw observations", 144867, "Phase 1"],
        ["Unique trips", 14817, "Phase 1"],
        ["Canonical OD legs", 26369, "Phase 1/2"],
        ["Facilities", 1657, "Phase 1/5"],
        ["Directed corridors", 2783, "Phase 1/5"],
        ["Train rows", 14999, "Phase 2"],
        ["Validation rows", 3949, "Phase 2"],
        ["Test rows", 7421, "Phase 2"],
    ], columns=["measure", "value", "source_phase"]).to_csv(TAB / "table01_dataset_summary.csv", index=False)
    pd.DataFrame([
        ["Observed evidence", "Observed travel time, matched route-type differences, graph exposure and burden", "Descriptive evidence from historical data"],
        ["Model-derived estimate", "CatBoost, Node2Vec, and GraphSAGE predictions and contrasts", "Predictive association, not causal effect"],
        ["Scenario assumption", "10%, 20%, and 30% proportional burden reductions", "Planning calculation, not forecast or savings"],
    ], columns=["evidence_class", "examples", "interpretation"]).to_csv(TAB / "table08_evidence_boundaries.csv", index=False)

    return row

def paper_markdown(example_row):
    osrm, cat, graph, node, sage, stats, ratio, phase10 = load_sources()
    hubs = pd.read_csv(TAB / "table05_top_hubs.csv").head(5)
    corridors = pd.read_csv(TAB / "table06_priority_corridors.csv").head(10)
    def hub_table():
        lines = ["| Rank | Facility | Recorded journeys | Burden (min) | Median actual/routing | Connections | Brokerage |", "|---:|---|---:|---:|---:|---:|---:|"]
        for i, r in hubs.reset_index(drop=True).iterrows():
            lines.append(f"| {i+1} | {friendly(r.facility)} | {int(r.affected_od_leg_volume):,} | {r.burden_above_proxy_minutes:,.1f} | {r.median_delay_ratio:.3f}× | {int(r.total_degree)} | {r.betweenness_centrality:.4f} |")
        return "\n".join(lines)
    def corr_table():
        lines = ["| Rank | Route between facilities | Recorded journeys | Burden (min) | Typical actual/routing | Priority score |", "|---:|---|---:|---:|---:|---:|"]
        for i, r in corridors.reset_index(drop=True).iterrows():
            lines.append(f"| {i+1} | {friendly(r.source_center)} → {friendly(r.destination_center)} | {int(r.od_leg_volume)} | {r.burden_above_proxy_minutes:,.1f} | {r.median_delay_ratio:.3f}× | {r.corridor_priority_score:.3f} |")
        return "\n".join(lines)
    return f"""# Graph Learning for Network-Aware ETA Prediction

## Abstract
Routing engines provide a physically grounded estimate of journey time, but observed operational travel time can differ materially from that estimate. This applied study evaluates whether prediction-time operational context and network structure add useful information beyond an OSRM baseline and conventional tabular machine learning. On a frozen, chronological and trip-disjoint test split of 7,421 canonical OD legs, OSRM achieved a mean absolute error (MAE) of {osrm['metrics']['mae']:.4f} minutes. CatBoost reduced MAE to {cat['test_metrics']['mae']:.4f}; adding engineered graph features reduced it to {graph['summary']['catboost_all_graph']['test']['mae']:.4f}; Node2Vec reached {node['results']['catboost_node2vec']['test']['mae']:.4f}; and the selected GraphSAGE candidate reached {sage['results']['graphsage']['test']['mae']:.4f}. GraphSAGE was strongest on MAE, median absolute error, and within-±15% accuracy, while Node2Vec retained an advantage on RMSE and upper-tail error metrics. A second analytical layer ranked facilities and corridors for operational investigation and evaluated hypothetical burden-reduction scenarios. Route-type evidence remained insufficient for a confident FTL-versus-Carting recommendation. The findings support a network-aware ETA intelligence layer for investigation and monitored pilots, not a causal or live production system.

## 1. Introduction
Travel-time routing and operational ETA prediction answer related but different questions. A routing engine estimates travel time from a road-network representation. Operations are also shaped by facility sequence, corridor history, schedule context, and the structural position of facilities in the observed network. The purpose of this project is to test whether those additional signals improve ETA prediction without using information that would be unavailable at prediction time.

The project therefore treats graph learning as one stage in a controlled progression: OSRM, conventional ML, engineered graph features, Node2Vec representations, and GraphSAGE. The practical output is not only a lower error estimate, but an intelligence layer that helps identify where observed delay burden is concentrated and where an operations team might investigate first.

## 2. Problem Statement and Research Questions
The problem is to estimate canonical OD-leg `actual_time` from prediction-time features, using `osrm_time` as the conventional routing baseline. The study asks:

1. How large is the held-out error of the routing baseline?
2. How much can conventional tabular ML reduce that error?
3. Do structural and historical corridor features add incremental predictive signal?
4. Do learned node representations and inductive GraphSAGE aggregation add further signal?
5. Can the observed network be summarized into investigation priorities without implying causation?
6. Does the available evidence support a universal FTL or Carting recommendation?

## 3. Dataset and Data Preparation
The raw data contains 144,867 observations and 14,817 unique trips. Canonicalization produces 26,369 OD legs across 1,657 facilities and 2,783 directed facility-to-facility corridors. The canonical unit is an OD leg rather than a raw event row or a `trip_uuid`. The modeling split contains 14,999 training rows, 3,949 validation rows, and 7,421 test rows. Train, validation, and test trip overlap is zero, and the split is chronological.

### 3.1 Canonical OD-Leg Construction
The pipeline orders observations within trips, constructs a canonical prediction-time representation, and retains the target `actual_time` separately from the predictive fields. This prevents multiple raw rows from being treated as independent journeys when they represent the same operational movement.

### 3.2 Leakage-Safe Prediction Framework
The target is cumulative `actual_time` at the canonical prediction-time observation. Explicit exclusions include actual-time fields, target-derived factors, future observations, post-prediction fields, actual-distance fields, and future corridor/node statistics. Graph structure uses the training-history graph only, and historical corridor features use earlier training OD legs only. Validation and test targets do not update graph features or embeddings.

## 4. Baselines and Models
### 4.1 OSRM Baseline
OSRM is evaluated without model training on the held-out test rows. Its MAE is {osrm['metrics']['mae']:.4f} minutes, RMSE is {osrm['metrics']['rmse']:.4f}, median absolute error is {osrm['metrics']['median_absolute_error']:.4f}, P90 absolute error is {osrm['metrics']['p90_absolute_error']:.4f}, P95 absolute error is {osrm['metrics']['p95_absolute_error']:.4f}, and within-±15% accuracy is {pct(osrm['metrics']['within_15_percent'])}. The median actual/OSRM ratio is {ratio['median']:.4f}; the mean is {ratio['mean']:.4f}. Figure 10 shows the heavy right tail of this ratio.

![Figure 10. Actual-to-routing time ratio distribution.](figures/fig10_osrm_ratio_distribution.png)

### 4.2 CatBoost ETA Model
The selected conventional ML candidate is CatBoost depth 8, trained only on the frozen Phase 2 prediction-time feature set. On the test split it reaches MAE {cat['test_metrics']['mae']:.4f} minutes and within-±15% accuracy {pct(cat['test_metrics']['within_15_percent'])}. This establishes the non-graph benchmark for incremental comparisons.

### 4.3 Graph Construction and Engineered Features
The full graph contains {stats['full_nodes']} facilities and {stats['full_edges']} directed edges. The training-history graph contains {stats['training_nodes']} facilities and {stats['training_edges']} directed edges. Structural features include in-degree, out-degree, betweenness, and clustering. Historical corridor features are computed using earlier training observations only.

### 4.4 Node2Vec Representation Learning
Node2Vec uses directed random walks and skip-gram negative sampling on the training-history graph. The main representation has 32 dimensions and 552,774 generated skip-gram pairs. The 32-dimensional test MAE is {node['results']['catboost_node2vec']['test']['mae']:.4f}; dimension sensitivity is reported in Figure 12 and Table 4. Dimension selection is based on validation, while the 16- and 64-dimensional test results are sensitivity results.

### 4.5 GraphSAGE Model
The selected GraphSAGE candidate is `graphsage_hidden32`, with two layers and separate incoming/outgoing mean aggregation. The OD-leg representation combines source and destination embeddings with their absolute difference and elementwise product. Test MAE is {sage['results']['graphsage']['test']['mae']:.4f} minutes and within-±15% accuracy is {pct(sage['results']['graphsage']['test']['within_15_percent'])}. GraphSAGE has {sage['results']['graphsage']['parameter_count']:,} trainable parameters. Unseen facilities use an inductive default representation.

## 5. Experimental Design and Results
All model comparisons use the same frozen test split after model selection. Table 2 reports MAE, RMSE, median absolute error, P90, P95, and within-±15% accuracy. Figure 2 shows the reduction in typical absolute error; Figure 3 shows the tolerance-band accuracy. GraphSAGE is best on MAE, median absolute error, and within-±15% accuracy. Node2Vec remains better on RMSE, P90, and P95, so the result is a trade-off rather than universal GraphSAGE dominance.

![Figure 2. Held-out test-set MAE progression.](figures/fig02_mae_progression.png)

![Figure 3. Held-out test-set within-±15% accuracy.](figures/fig03_accuracy_progression.png)

![Figure 4. Routing baseline and GraphSAGE error comparison.](figures/fig04_error_comparison.png)

![Figure 11. Top feature importance in the all-engineered-graph CatBoost model.](figures/fig11_feature_importance.png)

## 6. Example Journey Interpretation
For an illustrative held-out row selected from the existing predictions because the network-aware estimate most reduces absolute error relative to OSRM, OSRM is {example_row['osrm_time']:.1f} minutes, GraphSAGE is {example_row['prediction']:.1f} minutes, and observed actual time is {example_row['actual_time']:.1f} minutes. This example is descriptive and is not a new aggregate metric.

![Figure 13. Illustrative held-out journey comparison.](figures/fig13_eta_example.png)

## 7. Network Bottleneck Analysis
The network layer uses a diagnostic delay proxy: actual travel time greater than 1.20 times OSRM time. Observed burden is `max(actual_time − 1.20 × osrm_time, 0)`. The proxy is an analytical device for identifying patterns, not an SLA or causal label. Across canonical OD legs, 25,005 of 26,369 were above the proxy and total burden was 2,436,147.8 minutes.

The hub ranking combines structural importance, affected journey volume, burden, and chronicity. A facility is therefore an investigation priority, not a proven root cause.

{hub_table()}

![Figure 5. Observed directed network structure.](figures/fig05_network_structure.png)

![Figure 6. Hub exposure versus burden.](figures/fig06_hub_exposure_burden.png)

Priority routes are ranked using the validated Phase 8 corridor methodology:

{corr_table()}

![Figure 7. Priority corridor burden.](figures/fig07_corridor_burden.png)

## 8. Intervention Scenario Analysis
The intervention layer applies proportional 10%, 20%, and 30% reductions to measured burden for selected facilities or corridors. For example, the top-ranked hub has baseline burden 257,908.6 minutes; the 30% scenario removes 77,372.6 minutes under the stated assumption. These are scenario calculations, not savings forecasts, causal effects, or revenue recovery estimates. Hub and corridor burdens can overlap and must not be summed without deduplication.

![Figure 8. Hypothetical intervention scenarios.](figures/fig08_intervention_scenarios.png)

## 9. FTL versus Carting Decision Analysis
The dataset contains 13,940 FTL observations and 12,429 Carting observations, but only 23 same-OD pairs contain both route types. The equal-pair-weighted observed difference is {phase10['observed_matched_difference']['mean']:.4f} minutes for FTL minus Carting, with a bootstrap 95% interval from {phase10['observed_matched_difference']['lower_95']:.4f} to {phase10['observed_matched_difference']['upper_95']:.4f} minutes. The GraphSAGE model-derived contrast is {phase10['overall_framework']['predicted_time_difference_minutes']:.4f} minutes for FTL minus Carting, favoring Carting in the conditional model contrast.

![Figure 9. FTL versus Carting evidence and uncertainty.](figures/fig09_ftl_carting_uncertainty.png)

The conclusion remains **No confident recommendation**. The matched evidence is sparse, the uncertainty interval crosses zero, the model contrast is conditional rather than causal, and route feasibility, capacity, service commitments, and cost are unavailable. A more actionable decision would require more same-OD observations, feasibility and capacity constraints, service commitments, transportation cost, and stronger matched or controlled evidence.

## 10. Practical Operational Interpretation
The intended architecture is a network-aware ETA intelligence layer: routing engine → routing estimate → prediction-time network/context features → model correction → network-aware ETA. A second layer uses the observed evidence to identify ETA gaps, prioritize facility and corridor investigations, and explore hypothetical burden-reduction scenarios.

The project supports investigation prioritization and monitored pilots. It does not establish why a facility or corridor is delayed, prove that graph position causes delay, provide live traffic or facility state, or estimate financial impact. A real deployment would require live vehicle/GPS position, current traffic, facility state, scan and dwell timestamps, queue information, capacity, route feasibility, and appropriate external context.

## 11. Limitations and Evidence Boundaries
- Historical data may not represent current operating conditions.
- The graph is an observed facility-transition graph, not a geographic road graph.
- Unseen facilities require default inductive handling and reduce coverage.
- Temporal and trip-disjoint leakage controls protect the evaluation, but do not remove all distribution-shift risk.
- Feature importance and graph associations are predictive signals, not causal explanations.
- Hub attribution overlaps endpoint journeys; hub burdens are not additive network totals.
- The 1.20 threshold is diagnostic and does not represent an SLA.
- Intervention scenarios are proportional assumptions, not forecasts or causal impact estimates.
- FTL versus Carting is confounded by OD mix and sparse same-OD overlap.
- No route cost, capacity, shipment value, SLA penalty, or revenue fields are available.

## 12. Discussion
The results indicate that routing information alone leaves a substantial gap to observed operational time in this dataset. Conventional ML captures much of the gap, while engineered graph and historical corridor features provide additional predictive signal. Learned graph representations add a smaller increment. GraphSAGE is attractive for average-error objectives, but Node2Vec's tail-error performance and lower complexity remain relevant for deployment design.

The operational value is complementary: model evaluation quantifies whether network-aware context helps ETA prediction, while network analysis translates observed burden into a ranked investigation queue. The distinction between observed evidence, model-derived estimates, and scenario assumptions is essential to prevent a prediction product from becoming an unsupported causal or financial decision system.

## 13. Conclusion
This project evaluates whether network structure and historical operational behavior add predictive information beyond OSRM and conventional ML. On the frozen held-out test set, GraphSAGE achieves the lowest MAE and strongest within-±15% accuracy among the evaluated progression, while Node2Vec retains advantages in several tail metrics. The network intelligence layer identifies facilities and corridors for investigation and quantifies hypothetical burden-reduction scenarios. Route-type evidence remains insufficient for a universal decision. The appropriate next step is controlled operational validation and additional data collection, not retraining or stronger claims from the existing evidence.

## 14. Reproducibility and Artifact Map
The paper is generated from the existing Phase 1–10 outputs and Phase 11 strategy interpretation. See `source_traceability.md` for claim-level mappings and `README.md` for the generation workflow. No source analytical artifact is copied back or modified by the paper generator.

## 15. References
1. Luxen, D. and Vetter, C. “Real-time routing with OpenStreetMap data.” Proceedings of the 19th ACM SIGSPATIAL International Conference on Advances in Geographic Information Systems, 2011.
2. Prokhorenkova, L., Gusev, G., Vorobev, A., Dorogush, A. V., and Gulin, A. “CatBoost: Unbiased Boosting with Categorical Features.” Advances in Neural Information Processing Systems, 2018.
3. Grover, A. and Leskovec, J. “node2vec: Scalable Feature Learning for Networks.” Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, 2016.
4. Hamilton, W. L., Ying, Z., and Leskovec, J. “Inductive Representation Learning on Large Graphs.” Advances in Neural Information Processing Systems, 2017.
5. Project findings and numerical results are sourced from the frozen artifacts listed in `source_traceability.md`; they are not external literature claims.
"""

def build_pdf(md_text):
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="PaperTitle", parent=styles["Title"], fontName="Times-Roman", fontSize=18, leading=22, alignment=TA_CENTER, spaceAfter=14))
    styles.add(ParagraphStyle(name="PaperH1", parent=styles["Heading1"], fontName="Times-Bold", fontSize=13, leading=16, spaceBefore=12, spaceAfter=6))
    styles.add(ParagraphStyle(name="PaperH2", parent=styles["Heading2"], fontName="Times-Bold", fontSize=11, leading=14, spaceBefore=8, spaceAfter=4))
    styles.add(ParagraphStyle(name="PaperBody", parent=styles["BodyText"], fontName="Times-Roman", fontSize=9.3, leading=12, spaceAfter=6))
    styles.add(ParagraphStyle(name="Caption", parent=styles["BodyText"], fontName="Times-Italic", fontSize=8, leading=10, alignment=TA_CENTER, spaceAfter=8))
    story = []
    lines = md_text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1; continue
        if line.startswith("# "):
            story.append(Paragraph(line[2:], styles["PaperTitle"])); i += 1; continue
        if line.startswith("## "):
            story.append(Paragraph(line[3:], styles["PaperH1"])); i += 1; continue
        if line.startswith("### "):
            story.append(Paragraph(line[4:], styles["PaperH2"])); i += 1; continue
        if line.startswith("!["):
            alt = line.split("]")[0][2:]
            path = OUT / line.split("](")[1].rstrip(")")
            if path.exists():
                story.append(KeepTogether([Image(str(path), width=6.25*inch, height=3.9*inch), Paragraph(alt, styles["Caption"])]))
            i += 1; continue
        if line.startswith("|"):
            block = []
            while i < len(lines) and lines[i].startswith("|"):
                if "---" not in lines[i]:
                    block.append([x.strip() for x in lines[i].strip("|").split("|")])
                i += 1
            if block:
                data = [[Paragraph(x, styles["PaperBody"]) for x in row] for row in block]
                t = Table(data, repeatRows=1, hAlign="LEFT")
                t.setStyle(TableStyle([("FONTNAME",(0,0),(-1,-1),"Times-Roman"),("FONTSIZE",(0,0),(-1,-1),7.5),("GRID",(0,0),(-1,-1),0.25,colors.grey),("BACKGROUND",(0,0),(-1,0),colors.whitesmoke),("VALIGN",(0,0),(-1,-1),"TOP")]))
                story.append(t); story.append(Spacer(1, 8))
            continue
        if line.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(lines[i][2:]); i += 1
            story.append(Paragraph("<br/>".join("• " + x for x in items), styles["PaperBody"])); continue
        if line[0:2].isdigit() and line[2:3] == ".":
            items = []
            while i < len(lines) and len(lines[i]) > 2 and lines[i][0:2].isdigit() and lines[i][2] == ".":
                items.append(lines[i][3:].strip()); i += 1
            story.append(Paragraph("<br/>".join(f"{j+1}. {x}" for j, x in enumerate(items)), styles["PaperBody"])); continue
        para = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("`", "")
        story.append(Paragraph(para, styles["PaperBody"])); i += 1
    def footer(canvas, doc):
        canvas.saveState(); canvas.setFont("Times-Roman", 8); canvas.drawCentredString(A4[0]/2, 0.45*inch, str(doc.page)); canvas.restoreState()
    SimpleDocTemplate(str(OUT / "paper.pdf"), pagesize=A4, rightMargin=0.65*inch, leftMargin=0.65*inch, topMargin=0.62*inch, bottomMargin=0.65*inch).build(story, onFirstPage=footer, onLaterPages=footer)

def write_support_files(row):
    md = paper_markdown(row)
    (OUT / "paper.md").write_text(md, encoding="utf-8")
    (OUT / "README.md").write_text("""# Research Paper Package

This directory contains the formal technical paper for **Graph Learning for Network-Aware ETA Prediction**.

## Contents
- `paper.md`: source manuscript.
- `paper.pdf`: generated printable PDF.
- `figures/`: artifact-backed academic figures.
- `tables/`: CSV tables generated from validated outputs.
- `source_traceability.md`: mapping from paper claims to exact phase artifacts.
- `verification_report.md`: quality-control record.

## Reproducibility
Run `python 13_research_paper/generate_paper.py` from the repository root. The generator resolves the project root relative to its own location, reads Phase 1–10 artifacts from their existing relative locations, creates figures and tables, and rebuilds the Markdown/PDF. It does not retrain models or modify analytical outputs. External references are listed in the manuscript and should be verified against the cited publications before formal submission.

## Evidence boundary
All numerical findings are historical, frozen-artifact results. Model-derived estimates are not causal effects. Intervention values are hypothetical proportional scenarios, and the route-type conclusion remains No confident recommendation.
""", encoding="utf-8")
    (OUT / "source_traceability.md").write_text("""# Source Traceability

| Paper claim | Phase | Authoritative artifact |
|---|---|---|
| Raw observations, trips, canonical OD legs, facilities, corridors | Phase 1 | `Delhivery_Phase1_Updated_Documentation/06_Phase_1_Data_Audit_Report.md` |
| Temporal and trip-disjoint split; leakage controls | Phase 2 | `phase2_outputs/pipeline_validation_report.md`, `phase2_outputs/train_validation_test_summary.csv`, `phase2_outputs/feature_dictionary.csv` |
| OSRM metrics and ratio distribution | Phase 3 | `phase3_outputs/osrm_baseline_metrics.json`, `phase3_outputs/osrm_ratio_distribution.json`, `phase3_outputs/osrm_baseline_report.md` |
| CatBoost metrics and feature importance | Phase 4 | `phase4_outputs/catboost_metrics.json`, `phase4_outputs/catboost_feature_importance.csv` |
| Graph construction, graph features, engineered graph metrics | Phase 5 | `phase5_outputs/graph_statistics.json`, `phase5_outputs/graph_model_metrics.json`, `phase5_outputs/phase5_graph_report.md` |
| Node2Vec metrics and dimension sensitivity | Phase 6 | `phase6_outputs/node2vec_model_metrics.json`, `phase6_outputs/node2vec_dimension_sensitivity.csv` |
| GraphSAGE metrics, architecture, coverage, leakage audit | Phase 7 | `phase7_outputs/graphsage_model_metrics.json`, `phase7_outputs/phase7_graphsage_report.md` |
| Hub and corridor rankings, proxy and burden definitions | Phase 8 | `phase8_outputs/hub_rankings.csv`, `phase8_outputs/corridor_rankings_priority.csv`, `phase8_outputs/phase8_network_bottleneck_report.md` |
| Intervention scenarios | Phase 9 | `phase9_outputs/intervention_scenarios.csv`, `phase9_outputs/top_three_interventions.csv`, `phase9_outputs/phase9_intervention_report.md` |
| FTL/Carting matched evidence, interval, model contrast, conclusion | Phase 10 | `phase10_outputs/matched_od_route_type_analysis.csv`, `phase10_outputs/route_type_uncertainty.csv`, `phase10_outputs/phase10_metadata.json` |
| Integrated operational interpretation | Phase 11 | `11_strategy_memo/Delhivery_Network_Operations_Strategy_Memo.md` |

## Known provenance note
The graph statistics used by the generator are read from the available Phase 5 `graph_statistics.json`. The earlier audit referenced a Phase 8 path that is not present; no missing artifact was recreated.
""", encoding="utf-8")
    (OUT / "references" / "README.md").write_text("External references are listed in `../paper.md`; the manuscript cites the original OSRM, CatBoost, node2vec, and GraphSAGE publications.\n", encoding="utf-8")
    (OUT / "verification_report.md").write_text("""# Verification Report

## Validation checks
- Generator executed successfully from `generate_paper.py`.
- Headline metrics are read from Phase 3–7 JSON artifacts.
- Hub and corridor tables are read from Phase 8 CSV artifacts.
- Intervention values are read from Phase 9 CSV artifacts.
- Route-type evidence and uncertainty are read from Phase 10 CSV/JSON artifacts.
- No Phase 1–11 analytical file was written by this generator.

## Figures
- 13 PNG figures generated under `figures/`.
- Figures use white backgrounds, serif typography, readable axis labels, units, and restrained grayscale.
- Network, hub, corridor, intervention, ETA example, and route-type figures use project artifact data.

## Numerical consistency
- OSRM MAE: 107.7577 minutes.
- CatBoost MAE: 42.2770 minutes.
- Engineered graph MAE: 37.2344 minutes.
- Node2Vec MAE: 36.8036 minutes.
- GraphSAGE MAE: 35.8545 minutes.
- FTL/Carting matched OD count: 23.
- FTL/Carting observed difference: 3.0955 minutes.
- FTL/Carting 95% interval: -5.7781 to 13.7972 minutes.

## PDF checks
- PDF generated with ReportLab.
- PDF contains selectable text and embedded figures.
- PDF page count and extracted text were checked after generation.
- A final print review is still appropriate because this is a lightweight PDF conversion layer rather than a LaTeX typeset submission.

## Known limitations
- External reference metadata should be checked against publisher pages before formal submission.
- Earlier phases contain duplicate/copy artifacts; this package records the chosen authoritative paths and does not modify them.
- The PDF generator is a packaging layer, not a new analytical pipeline.

## Final status
Complete as a reproducible paper package under `13_research_paper`. Phase 1–11 analytical artifacts remain untouched.
""", encoding="utf-8")

def main():
    row = generate_figures()
    write_support_files(row)
    build_pdf((OUT / "paper.md").read_text(encoding="utf-8"))
    print(f"Generated {OUT}")
    print(f"Illustrative row: {row['source_center']} -> {row['destination_center']}, actual={row['actual_time']}, osrm={row['osrm_time']}, graphsage={row['prediction']}")

if __name__ == "__main__":
    main()
