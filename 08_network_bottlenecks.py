import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parent
INPUT_PATH = PROJECT_DIR / "phase5_outputs" / "canonical_od_leg_graph_features.csv"
TRAINING_EDGES_PATH = (
    PROJECT_DIR / "phase5_outputs" / "graph_edges_training_history.csv"
)
OUTPUT_DIR = PROJECT_DIR / "phase8_outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

TARGET = "actual_time"
OSRM = "osrm_time"
PROXY_THRESHOLD = 1.20
MIN_CORRIDOR_OBSERVATIONS = 10
MIN_HUB_OBSERVATIONS = 30
TOP_N = 5
SCENARIO_REDUCTION_RATES = [0.10, 0.20, 0.30]


def percentile_rank(series):
    if series.nunique(dropna=False) <= 1:
        return pd.Series(0.5, index=series.index)
    return series.rank(method="average", pct=True).fillna(0.0)


def build_training_graph(edges):
    graph = nx.DiGraph()
    graph.add_edges_from(
        edges[["source_center", "destination_center"]].itertuples(
            index=False, name=None
        )
    )
    return graph


def corridor_statistics(frame):
    data = frame.copy()
    data["delay_ratio"] = data[TARGET] / data[OSRM]
    data["proxy_delayed"] = data["delay_ratio"] > PROXY_THRESHOLD
    data["excess_over_osrm"] = np.maximum(data[TARGET] - data[OSRM], 0.0)
    data["burden_above_proxy"] = np.maximum(
        data[TARGET] - PROXY_THRESHOLD * data[OSRM], 0.0
    )
    grouped = (
        data.groupby(["source_center", "destination_center"], as_index=False)
        .agg(
            od_leg_volume=("od_leg_id", "nunique"),
            delayed_od_leg_volume=("proxy_delayed", "sum"),
            delayed_rate=("proxy_delayed", "mean"),
            median_delay_ratio=("delay_ratio", "median"),
            p90_delay_ratio=("delay_ratio", lambda x: float(np.percentile(x, 90))),
            p95_delay_ratio=("delay_ratio", lambda x: float(np.percentile(x, 95))),
            mean_actual_time=(TARGET, "mean"),
            mean_osrm_time=(OSRM, "mean"),
            excess_over_osrm_minutes=("excess_over_osrm", "sum"),
            burden_above_proxy_minutes=("burden_above_proxy", "sum"),
        )
    )
    grouped["chronically_delayed"] = (
        (grouped["od_leg_volume"] >= MIN_CORRIDOR_OBSERVATIONS)
        & (grouped["delayed_rate"] >= 0.50)
    )
    eligible = grouped[grouped["od_leg_volume"] >= MIN_CORRIDOR_OBSERVATIONS].copy()
    eligible["volume_rank"] = percentile_rank(eligible["od_leg_volume"])
    eligible["burden_rank"] = percentile_rank(
        eligible["burden_above_proxy_minutes"]
    )
    eligible["chronicity_rank"] = percentile_rank(eligible["delayed_rate"])
    eligible["severity_rank"] = percentile_rank(eligible["median_delay_ratio"])
    eligible["corridor_priority_score"] = (
        0.45 * eligible["burden_rank"]
        + 0.25 * eligible["volume_rank"]
        + 0.20 * eligible["chronicity_rank"]
        + 0.10 * eligible["severity_rank"]
    )
    eligible["burden_share"] = eligible["burden_above_proxy_minutes"] / max(
        eligible["burden_above_proxy_minutes"].sum(), 1e-9
    )
    return grouped, eligible.sort_values(
        ["chronically_delayed", "corridor_priority_score", "od_leg_volume"],
        ascending=[False, False, False],
    )


def hub_statistics(frame, graph, corridor_stats):
    data = frame.copy()
    data["delay_ratio"] = data[TARGET] / data[OSRM]
    data["proxy_delayed"] = data["delay_ratio"] > PROXY_THRESHOLD
    data["excess_over_osrm"] = np.maximum(data[TARGET] - data[OSRM], 0.0)
    data["burden_above_proxy"] = np.maximum(
        data[TARGET] - PROXY_THRESHOLD * data[OSRM], 0.0
    )
    facilities = sorted(
        set(data["source_center"]) | set(data["destination_center"])
    )
    betweenness = nx.betweenness_centrality(graph, normalized=True)
    clustering = nx.clustering(graph)
    rows = []
    incoming_corridors = {}
    outgoing_corridors = {}
    for facility in facilities:
        incident = data[
            data["source_center"].eq(facility)
            | data["destination_center"].eq(facility)
        ].drop_duplicates("od_leg_id")
        incoming = data[data["destination_center"].eq(facility)]
        outgoing = data[data["source_center"].eq(facility)]
        incoming_corridors[facility] = corridor_stats[
            corridor_stats["destination_center"].eq(facility)
        ].sort_values(
            ["burden_above_proxy_minutes", "od_leg_volume"],
            ascending=[False, False],
        )
        outgoing_corridors[facility] = corridor_stats[
            corridor_stats["source_center"].eq(facility)
        ].sort_values(
            ["burden_above_proxy_minutes", "od_leg_volume"],
            ascending=[False, False],
        )
        rows.append(
            {
                "facility": facility,
                "affected_od_leg_volume": int(len(incident)),
                "incoming_od_leg_volume": int(len(incoming)),
                "outgoing_od_leg_volume": int(len(outgoing)),
                "affected_delayed_volume": int(incident["proxy_delayed"].sum()),
                "affected_delayed_rate": float(incident["proxy_delayed"].mean())
                if len(incident)
                else 0.0,
                "median_delay_ratio": float(incident["delay_ratio"].median())
                if len(incident)
                else 0.0,
                "p90_delay_ratio": float(
                    np.percentile(incident["delay_ratio"], 90)
                )
                if len(incident)
                else 0.0,
                "excess_over_osrm_minutes": float(
                    incident["excess_over_osrm"].sum()
                ),
                "burden_above_proxy_minutes": float(
                    incident["burden_above_proxy"].sum()
                ),
                "in_degree": int(graph.in_degree[facility])
                if facility in graph
                else 0,
                "out_degree": int(graph.out_degree[facility])
                if facility in graph
                else 0,
                "total_degree": int(graph.degree[facility])
                if facility in graph
                else 0,
                "betweenness_centrality": float(betweenness.get(facility, 0.0)),
                "clustering_coefficient": float(clustering.get(facility, 0.0)),
            }
        )
    hubs = pd.DataFrame(rows)
    hubs["structural_rank"] = (
        0.45 * percentile_rank(hubs["total_degree"])
        + 0.40 * percentile_rank(hubs["betweenness_centrality"])
        + 0.15 * percentile_rank(hubs["clustering_coefficient"])
    )
    hubs["volume_rank"] = percentile_rank(hubs["affected_od_leg_volume"])
    hubs["burden_rank"] = percentile_rank(hubs["burden_above_proxy_minutes"])
    hubs["chronicity_rank"] = percentile_rank(hubs["affected_delayed_rate"])
    hubs["hub_priority_score"] = (
        0.35 * hubs["structural_rank"]
        + 0.30 * hubs["burden_rank"]
        + 0.25 * hubs["volume_rank"]
        + 0.10 * hubs["chronicity_rank"]
    )
    total_burden = max(hubs["burden_above_proxy_minutes"].sum(), 1e-9)
    hubs["network_burden_share"] = (
        hubs["burden_above_proxy_minutes"] / total_burden
    )
    hubs["major_incoming_corridors"] = hubs["facility"].map(
        lambda facility: format_corridors(incoming_corridors[facility])
    )
    hubs["major_outgoing_corridors"] = hubs["facility"].map(
        lambda facility: format_corridors(outgoing_corridors[facility])
    )
    hubs["diagnostic_explanation"] = hubs.apply(diagnostic_explanation, axis=1)
    hubs["candidate_intervention"] = hubs.apply(candidate_intervention, axis=1)
    return hubs.sort_values(
        ["hub_priority_score", "affected_od_leg_volume"],
        ascending=[False, False],
    )


def format_corridors(corridors):
    if corridors.empty:
        return ""
    rows = []
    for _, row in corridors.head(3).iterrows():
        rows.append(
            f"{row['source_center']}->{row['destination_center']} "
            f"(n={int(row['od_leg_volume'])}, delayed={row['delayed_rate']:.1%}, "
            f"burden={row['burden_above_proxy_minutes']:.0f}m)"
        )
    return "; ".join(rows)


def diagnostic_explanation(row):
    explanations = []
    if row["betweenness_centrality"] >= 0.01:
        explanations.append("high network brokerage")
    if row["in_degree"] > row["out_degree"] * 1.5:
        explanations.append("inbound accumulation/receiving concentration")
    elif row["out_degree"] > row["in_degree"] * 1.5:
        explanations.append("outbound dispatch concentration")
    else:
        explanations.append("balanced inbound/outbound connectivity")
    if row["affected_delayed_rate"] >= 0.50:
        explanations.append("persistent proxy delay on incident legs")
    if row["affected_od_leg_volume"] >= 500:
        explanations.append("high operational exposure")
    return "; ".join(explanations)


def candidate_intervention(row):
    if row["in_degree"] > row["out_degree"] * 1.5:
        return "Review inbound receiving, sort capacity, and arrival-wave controls"
    if row["out_degree"] > row["in_degree"] * 1.5:
        return "Review dispatch sequencing, cut-off adherence, and outbound staging"
    return "Review hub throughput, handoff timing, and corridor-level operating windows"


def scenario_rows(frame, ranked_hubs, ranked_corridors):
    data = frame.copy()
    data["delay_ratio"] = data[TARGET] / data[OSRM]
    data["proxy_delayed"] = data["delay_ratio"] > PROXY_THRESHOLD
    data["burden_above_proxy"] = np.maximum(
        data[TARGET] - PROXY_THRESHOLD * data[OSRM], 0.0
    )
    data["excess_over_osrm"] = np.maximum(data[TARGET] - data[OSRM], 0.0)
    targets = []
    for _, row in ranked_hubs.head(TOP_N).iterrows():
        mask = data["source_center"].eq(row["facility"]) | data[
            "destination_center"
        ].eq(row["facility"])
        targets.append(("hub", row["facility"], mask))
    for _, row in ranked_corridors.head(10).iterrows():
        mask = data["source_center"].eq(row["source_center"]) & data[
            "destination_center"
        ].eq(row["destination_center"])
        targets.append(
            (
                "corridor",
                f"{row['source_center']} -> {row['destination_center']}",
                mask,
            )
        )

    rows = []
    for entity_type, target, mask in targets:
        subset = data.loc[mask].drop_duplicates("od_leg_id").copy()
        if subset.empty:
            continue
        baseline_burden = float(subset["burden_above_proxy"].sum())
        baseline_proxy_delayed = int(subset["proxy_delayed"].sum())
        baseline_exposure = int(len(subset))
        baseline_excess = float(subset["excess_over_osrm"].sum())
        for reduction in SCENARIO_REDUCTION_RATES:
            burden_reduction = baseline_burden * reduction
            gap_actual = subset[TARGET] - reduction * subset["excess_over_osrm"]
            gap_ratio = gap_actual / subset[OSRM]
            gap_proxy_delayed = gap_ratio > PROXY_THRESHOLD
            rows.append(
                {
                    "entity_type": entity_type,
                    "target": target,
                    "scenario_reduction": reduction,
                    "baseline_affected_od_leg_volume": baseline_exposure,
                    "baseline_burden_above_proxy_minutes": baseline_burden,
                    "baseline_proxy_delayed_volume": baseline_proxy_delayed,
                    "scenario_burden_minutes_reduced": burden_reduction,
                    "scenario_burden_minutes_remaining": baseline_burden
                    - burden_reduction,
                    "burden_affected_od_legs_remaining": int(
                        (
                            subset["burden_above_proxy"] * (1 - reduction)
                            > 0
                        ).sum()
                    ),
                    "gap_scenario_proxy_delayed_volume": int(
                        gap_proxy_delayed.sum()
                    ),
                    "gap_scenario_proxy_delayed_legs_avoided": int(
                        baseline_proxy_delayed - gap_proxy_delayed.sum()
                    ),
                    "gap_scenario_proxy_delayed_rate": float(
                        gap_proxy_delayed.mean()
                    ),
                    "gap_scenario_actual_excess_minutes_remaining": float(
                        baseline_excess * (1 - reduction)
                    ),
                    "scenario_type": "assumption: proportional burden/gap reduction",
                }
            )
    return pd.DataFrame(rows)


def intervention_recommendations(frame, ranked_hubs, ranked_corridors):
    route_overlap = (
        frame.groupby(["source_center", "destination_center"])["route_type"]
        .nunique()
        .reset_index(name="route_type_count")
    )
    overlap_lookup = {
        (row["source_center"], row["destination_center"]): int(
            row["route_type_count"]
        )
        for _, row in route_overlap.iterrows()
    }
    rows = []
    for _, hub in ranked_hubs.head(TOP_N).iterrows():
        target = hub["facility"]
        rows.extend(
            [
                {
                    "entity_type": "hub",
                    "target": target,
                    "category": "facility_process",
                    "evidence": "Observed high incident volume and burden with training-graph structural importance",
                    "recommendation": hub["candidate_intervention"],
                    "required_validation_data": "facility scan timestamps, receiving/dispatch timestamps, queue dwell, sort events, staffing/capacity proxies",
                    "support": "prioritize for investigation",
                },
                {
                    "entity_type": "hub",
                    "target": target,
                    "category": "parallel_corridor",
                    "evidence": "Observed multiple incoming/outgoing corridors",
                    "recommendation": "Evaluate rerouting or parallel-corridor allocation using service feasibility and operating-window data",
                    "required_validation_data": "available alternative corridors, lane capacity, cost, service constraints, handoff timestamps",
                    "support": "hypothesis only",
                },
                {
                    "entity_type": "hub",
                    "target": target,
                    "category": "scheduling_cutoff",
                    "evidence": "Observed delay concentration by corridor; causality not identified",
                    "recommendation": "Test cutoff and departure-wave changes against before/after delay outcomes",
                    "required_validation_data": "cutoff adherence, scheduled/actual departure, arrival-window and missed-wave records",
                    "support": "hypothesis only",
                },
                {
                    "entity_type": "hub",
                    "target": target,
                    "category": "route_type_shift",
                    "evidence": "Route type is observed, but same-OD overlap is limited across the project",
                    "recommendation": "Do not make a route-type shift decision from this dataset; use route type only for a controlled operational test",
                    "required_validation_data": "same-OD route-type assignment, comparable shipment mix, cost, capacity, and randomized/controlled outcome data",
                    "support": "not supported as causal claim",
                },
            ]
        )
    for _, corridor in ranked_corridors.head(10).iterrows():
        key = (corridor["source_center"], corridor["destination_center"])
        corridor_name = f"{key[0]} -> {key[1]}"
        overlap_support = (
            "route types observed"
            if overlap_lookup.get(key, 0) > 1
            else "single route type observed"
        )
        rows.extend(
            [
                {
                    "entity_type": "corridor",
                    "target": corridor_name,
                    "category": "scheduling_cutoff",
                    "evidence": f"Observed {corridor['od_leg_volume']} OD legs, {corridor['delayed_rate']:.1%} proxy-delayed, and {corridor['burden_above_proxy_minutes']:.1f} burden minutes",
                    "recommendation": "Test departure-wave, cutoff adherence, and operating-window changes on this corridor",
                    "required_validation_data": "scheduled/actual departure, cutoff adherence, transit handoffs, missed connection and delay reason fields",
                    "support": "prioritize for investigation",
                },
                {
                    "entity_type": "corridor",
                    "target": corridor_name,
                    "category": "parallel_corridor",
                    "evidence": "Priority is based on observed corridor burden and volume",
                    "recommendation": "Evaluate feasible parallel routing or alternate handoff sequence",
                    "required_validation_data": "alternate lane availability, capacity, cost, service constraints, and comparable route outcomes",
                    "support": "hypothesis only",
                },
                {
                    "entity_type": "corridor",
                    "target": corridor_name,
                    "category": "route_type_shift",
                    "evidence": f"{overlap_support}; route-type causality is not established",
                    "recommendation": "Consider only as a controlled experiment after same-OD comparability is established",
                    "required_validation_data": "same-OD route-type overlap, matched shipment characteristics, cost, capacity, and controlled outcomes",
                    "support": "not supported as causal claim",
                },
            ]
        )
    return pd.DataFrame(rows)


def uncertainty_table():
    return pd.DataFrame(
        [
            {
                "item": "Delay proxy",
                "assumption_or_limitation": "actual_time / osrm_time > 1.20 is a challenge-defined diagnostic proxy",
                "impact": "Does not establish contractual lateness or customer harm",
                "validation_data_needed": "SLA definitions, promised timestamps, actual delivery commitments",
            },
            {
                "item": "Burden construction",
                "assumption_or_limitation": "Burden uses max(actual_time - 1.20*osrm_time, 0)",
                "impact": "Exposure proxy; not a causal decomposition of delay",
                "validation_data_needed": "stage-level dwell and delay-reason fields",
            },
            {
                "item": "Scenario reduction",
                "assumption_or_limitation": "10/20/30% reduction is proportional and immediately realized",
                "impact": "Counterfactual only; no implementation cost, capacity, or substitution effects modeled",
                "validation_data_needed": "pilot results, capacity constraints, rerouting effects, operating cost",
            },
            {
                "item": "Hub attribution",
                "assumption_or_limitation": "An incident OD leg is attributed to both endpoints when ranking hubs",
                "impact": "Hub burdens overlap and must not be summed as independent network totals",
                "validation_data_needed": "event-level facility dwell and handoff attribution",
            },
            {
                "item": "Route-type intervention",
                "assumption_or_limitation": "Limited same-OD FTL/Carting overlap prevents causal comparison",
                "impact": "Route-type shift is hypothesis-only",
                "validation_data_needed": "matched same-OD experiments or robust observational controls",
            },
            {
                "item": "Financial impact",
                "assumption_or_limitation": "Shipment value, penalty, retention, and cost fields are absent",
                "impact": "Revenue-at-risk and ROI cannot be calculated",
                "validation_data_needed": "shipment value, margin, SLA penalty, cancellation, and intervention cost data",
            },
        ]
    )


def make_visualizations(hubs, corridors, graph):
    top_hubs = hubs.head(15).sort_values("hub_priority_score")
    figure, axis = plt.subplots(figsize=(10, 7))
    axis.barh(
        top_hubs["facility"],
        top_hubs["hub_priority_score"],
        color="tab:red",
    )
    axis.set_title("Hub priority: structure + exposure + delay burden")
    axis.set_xlabel("Composite priority score")
    figure.tight_layout()
    figure.savefig(OUTPUT_DIR / "top_hub_priority.png", dpi=160)
    plt.close(figure)

    figure, axis = plt.subplots(figsize=(10, 7))
    scatter = axis.scatter(
        corridors["od_leg_volume"],
        corridors["burden_above_proxy_minutes"],
        c=corridors["delayed_rate"],
        s=np.maximum(corridors["median_delay_ratio"], 1.0) * 18,
        alpha=0.7,
        cmap="YlOrRd",
    )
    axis.set_xscale("log")
    axis.set_yscale("log")
    axis.set_xlabel("Canonical OD-leg volume, log scale")
    axis.set_ylabel("Burden above 1.20 proxy, minutes, log scale")
    axis.set_title("Corridor exposure versus delay burden")
    figure.colorbar(scatter, ax=axis, label="Delayed-leg rate")
    figure.tight_layout()
    figure.savefig(OUTPUT_DIR / "corridor_exposure_burden.png", dpi=160)
    plt.close(figure)

    selected = set(hubs.head(5)["facility"])
    selected_edges = [
        (source, destination)
        for source, destination in graph.edges()
        if source in selected or destination in selected
    ]
    subgraph = nx.DiGraph()
    subgraph.add_edges_from(selected_edges)
    subgraph.add_nodes_from(selected)
    figure, axis = plt.subplots(figsize=(11, 9))
    positions = nx.spring_layout(subgraph, seed=42)
    nx.draw_networkx_edges(
        subgraph,
        positions,
        ax=axis,
        alpha=0.35,
        arrows=True,
        arrowsize=9,
    )
    nx.draw_networkx_nodes(
        subgraph,
        positions,
        ax=axis,
        nodelist=list(subgraph.nodes),
        node_color=[
            "tab:red" if node in selected else "lightgray"
            for node in subgraph.nodes
        ],
        node_size=[180 if node in selected else 50 for node in subgraph.nodes],
    )
    nx.draw_networkx_labels(
        subgraph,
        positions,
        ax=axis,
        labels={node: node for node in selected},
        font_size=8,
    )
    axis.set_title("Training-history network around top five hubs")
    axis.axis("off")
    figure.tight_layout()
    figure.savefig(OUTPUT_DIR / "top_hub_network.png", dpi=160)
    plt.close(figure)


def write_report(hubs, corridors, graph, totals, scenarios, recommendations):
    top_hubs = hubs.head(TOP_N)
    top_corridors = corridors.head(15)
    chronically_delayed = corridors[corridors["chronically_delayed"]].head(15)
    lines = [
        "# Phase 8 Network Bottleneck and Corridor Intelligence",
        "",
        "## Scope and Definitions",
        "",
        "- Structural metrics are computed from the validated Phase 5 training-history directed graph.",
        "- Observed delay behavior uses canonical OD-leg observations and the challenge proxy `actual_time / osrm_time > 1.20`.",
        f"- Corridor chronicity requires at least {MIN_CORRIDOR_OBSERVATIONS} observed OD legs and a delayed-leg rate of at least 50%.",
        "- Delay burden is defined as `max(actual_time - 1.20 * osrm_time, 0)` and is reported in minutes.",
        "- Hub affected volume counts each incident canonical OD leg once, even when the hub is both endpoint fields in a row.",
        "- Composite rankings combine percentile-ranked burden, volume, chronicity, and structural importance; they are not ratio-only rankings.",
        "",
        "## Observed Dataset",
        "",
        f"- Canonical OD legs: {totals['od_legs']:,}.",
        f"- Facilities observed: {totals['facilities']:,}.",
        f"- Directed corridors observed: {totals['corridors']:,}.",
        f"- OD legs above the 1.20 proxy: {totals['delayed_legs']:,} ({totals['delayed_rate']:.2%}).",
        f"- Total burden above proxy: {totals['burden_minutes']:,.1f} minutes.",
        "",
        "## Top Five Hub Priorities",
        "",
        "| Rank | Facility | Score | Structural | Affected legs | Delayed rate | Burden min | Burden share | In/Out degree |",
        "|---:|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for rank, (_, row) in enumerate(top_hubs.iterrows(), 1):
        lines.append(
            f"| {rank} | `{row['facility']}` | {row['hub_priority_score']:.3f} | "
            f"{row['structural_rank']:.3f} | {int(row['affected_od_leg_volume']):,} | "
            f"{row['affected_delayed_rate']:.2%} | {row['burden_above_proxy_minutes']:,.1f} | "
            f"{row['network_burden_share']:.2%} | {row['in_degree']}/{row['out_degree']} |"
        )
    lines.extend(["", "### Hub Diagnostics", ""])
    for rank, (_, row) in enumerate(top_hubs.iterrows(), 1):
        lines.extend(
            [
                f"{rank}. `{row['facility']}`",
                f"   Structural importance: degree={row['total_degree']}, betweenness={row['betweenness_centrality']:.6f}, clustering={row['clustering_coefficient']:.6f}.",
                f"   Delay behavior: median ratio={row['median_delay_ratio']:.3f}, P90 ratio={row['p90_delay_ratio']:.3f}, affected delayed rate={row['affected_delayed_rate']:.2%}.",
                f"   Volume/burden: {int(row['affected_od_leg_volume']):,} affected OD legs; {row['burden_above_proxy_minutes']:,.1f} burden minutes ({row['network_burden_share']:.2%} of ranked hub burden).",
                f"   Major incoming corridors: {row['major_incoming_corridors'] or 'none eligible'}.",
                f"   Major outgoing corridors: {row['major_outgoing_corridors'] or 'none eligible'}.",
                f"   Diagnostic explanation: {row['diagnostic_explanation']}.",
                f"   Candidate intervention: {row['candidate_intervention']}.",
                "",
            ]
        )
    lines.extend(
        [
            "## Chronic Corridor Priorities",
            "",
            "| Rank | Corridor | OD legs | Delayed rate | Median ratio | Burden min | Burden share | Priority score |",
            "|---:|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for rank, (_, row) in enumerate(chronically_delayed.iterrows(), 1):
        lines.append(
            f"| {rank} | `{row['source_center']} -> {row['destination_center']}` | "
            f"{int(row['od_leg_volume']):,} | {row['delayed_rate']:.2%} | "
            f"{row['median_delay_ratio']:.3f} | {row['burden_above_proxy_minutes']:,.1f} | "
            f"{row['burden_share']:.2%} | {row['corridor_priority_score']:.3f} |"
        )
    lines.extend(
        [
            "",
            "## Top Combined Corridor Priorities",
            "",
            "| Rank | Corridor | OD legs | Delayed rate | Median ratio | Burden min | Priority score |",
            "|---:|---|---:|---:|---:|---:|---:|",
        ]
    )
    for rank, (_, row) in enumerate(top_corridors.iterrows(), 1):
        lines.append(
            f"| {rank} | `{row['source_center']} -> {row['destination_center']}` | "
            f"{int(row['od_leg_volume']):,} | {row['delayed_rate']:.2%} | "
            f"{row['median_delay_ratio']:.3f} | {row['burden_above_proxy_minutes']:,.1f} | "
            f"{row['corridor_priority_score']:.3f} |"
        )
    lines.extend(
        [
            "",
            "## Scenario Analysis",
            "",
            "Scenario rows are assumptions, not observed outcomes. Burden-abatement columns reduce above-proxy burden proportionally. Gap-scenario columns reduce the observed positive actual-minus-OSRM gap and then recompute proxy status.",
            "",
            "| Entity | Target | Reduction | Baseline legs | Baseline burden min | Burden reduced min | Proxy-delayed legs avoided | Proxy-delayed rate after gap scenario |",
            "|---|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for _, row in scenarios.iterrows():
        lines.append(
            f"| {row['entity_type']} | `{row['target']}` | {row['scenario_reduction']:.0%} | "
            f"{int(row['baseline_affected_od_leg_volume']):,} | "
            f"{row['baseline_burden_above_proxy_minutes']:,.1f} | "
            f"{row['scenario_burden_minutes_reduced']:,.1f} | "
            f"{int(row['gap_scenario_proxy_delayed_legs_avoided']):,} | "
            f"{row['gap_scenario_proxy_delayed_rate']:.2%} |"
        )
    lines.extend(
        [
            "",
            "## Intervention Categories",
            "",
            "| Entity | Target | Category | Evidence | Recommendation | Support | Required validation data |",
            "|---|---|---|---|---|---|---|",
        ]
    )
    for _, row in recommendations.iterrows():
        lines.append(
            f"| {row['entity_type']} | `{row['target']}` | {row['category']} | "
            f"{row['evidence']} | {row['recommendation']} | {row['support']} | "
            f"{row['required_validation_data']} |"
        )
    lines.extend(
        [
            "",
            "## Evidence Boundaries",
            "",
            "- Observed statistics: OD-leg volumes, ratios, delayed rates, burden minutes, degrees, betweenness, and clustering.",
            "- Model-derived estimates: none used in the rankings; Phase 4-7 predictive models are not treated as operational measurements here.",
            "- Assumptions: the 1.20 ratio is a challenge-defined diagnostic proxy, not an SLA; 50% delayed rate and 10-leg minimum are analytical thresholds; burden minutes are an exposure proxy, not revenue-at-risk.",
            "- These results do not establish contractual SLA breaches, root cause, staffing requirements, or revenue impact.",
            "- Revenue-at-risk cannot be defensibly calculated from this dataset. Once shipment-value, margin, penalty, cancellation, and intervention-cost fields are available, estimate impact as affected shipment volume × attributable financial loss per shipment, with uncertainty bounds and a controlled pre/post evaluation.",
            "",
            "## Intervention Recommendation",
            "",
            f"Proceed first with the top {TOP_N} hubs and the chronic corridors listed above, prioritizing entities with both high burden and high affected volume. Begin intervention analysis with receiving/dispatch timestamps, scan dwell, capacity, handoff queues, and corridor operating windows; those causal fields are not present in the current dataset.",
            "",
            "The rankings identify where to investigate, not which intervention will work. Operational validation is required before action.",
        ]
    )
    (OUTPUT_DIR / "phase8_network_bottleneck_report.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def main():
    frame = pd.read_csv(INPUT_PATH)
    if frame["od_leg_id"].nunique() != len(frame):
        raise ValueError("Canonical dataset contains duplicate OD-leg IDs")
    if frame[[TARGET, OSRM]].isna().any().any():
        raise ValueError("Missing actual_time or osrm_time")
    if (frame[[TARGET, OSRM]] <= 0).any().any():
        raise ValueError("Non-positive actual_time or osrm_time")
    training_edges = pd.read_csv(TRAINING_EDGES_PATH)
    graph = build_training_graph(training_edges)
    full_corridors, ranked_corridors = corridor_statistics(frame)
    ranked_hubs = hub_statistics(frame, graph, full_corridors)
    ranked_hubs.to_csv(OUTPUT_DIR / "hub_rankings.csv", index=False)
    full_corridors.to_csv(OUTPUT_DIR / "corridor_rankings_all.csv", index=False)
    ranked_corridors.to_csv(OUTPUT_DIR / "corridor_rankings_priority.csv", index=False)
    scenarios = scenario_rows(frame, ranked_hubs, ranked_corridors)
    scenarios.to_csv(OUTPUT_DIR / "intervention_scenarios.csv", index=False)
    recommendations = intervention_recommendations(
        frame, ranked_hubs, ranked_corridors
    )
    recommendations.to_csv(
        OUTPUT_DIR / "intervention_recommendations.csv", index=False
    )
    uncertainty = uncertainty_table()
    uncertainty.to_csv(OUTPUT_DIR / "uncertainty_assumptions.csv", index=False)

    delay_ratio = frame[TARGET] / frame[OSRM]
    burden = np.maximum(frame[TARGET] - PROXY_THRESHOLD * frame[OSRM], 0.0)
    totals = {
        "od_legs": int(len(frame)),
        "facilities": int(
            pd.unique(
                pd.concat([frame["source_center"], frame["destination_center"]])
            ).size
        ),
        "corridors": int(
            frame[["source_center", "destination_center"]]
            .drop_duplicates()
            .shape[0]
        ),
        "delayed_legs": int((delay_ratio > PROXY_THRESHOLD).sum()),
        "delayed_rate": float((delay_ratio > PROXY_THRESHOLD).mean()),
        "burden_minutes": float(burden.sum()),
    }
    make_visualizations(ranked_hubs, ranked_corridors, graph)
    metadata = {
        "proxy_threshold": PROXY_THRESHOLD,
        "minimum_corridor_observations": MIN_CORRIDOR_OBSERVATIONS,
        "hub_score_weights": {
            "structural": 0.35,
            "burden": 0.30,
            "affected_volume": 0.25,
            "chronicity": 0.10,
        },
        "corridor_score_weights": {
            "burden": 0.45,
            "volume": 0.25,
            "chronicity": 0.20,
            "severity": 0.10,
        },
        "structural_graph_source": "phase5 training-history graph",
        "observed_statistics_source": "phase5 canonical OD-leg graph-feature dataset",
        "model_derived_estimates_used": False,
        "contractual_sla_or_revenue_claims": False,
        "totals": totals,
    }
    (OUTPUT_DIR / "phase8_metadata.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )
    write_report(
        ranked_hubs,
        ranked_corridors,
        graph,
        totals,
        scenarios,
        recommendations,
    )
    print(json.dumps(metadata, indent=2))
    print("Network bottleneck intelligence: PASS")


if __name__ == "__main__":
    main()
