import importlib.util
import json
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parent
PHASE8_SCRIPT = PROJECT_DIR / "08_network_bottlenecks.py"
INPUT_PATH = PROJECT_DIR / "phase5_outputs" / "canonical_od_leg_graph_features.csv"
TRAINING_EDGES_PATH = (
    PROJECT_DIR / "phase5_outputs" / "graph_edges_training_history.csv"
)
OUTPUT_DIR = PROJECT_DIR / "phase9_outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

TARGET = "actual_time"
OSRM = "osrm_time"
PROXY_THRESHOLD = 1.20
TOP_HUBS = 5
TOP_CORRIDORS = 10
SCENARIO_RATES = [0.10, 0.20, 0.30]


def load_phase8_module():
    spec = importlib.util.spec_from_file_location("phase8_bottlenecks", PHASE8_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.OUTPUT_DIR = OUTPUT_DIR
    return module


def top_three_interventions(scenarios, hubs, corridors):
    rows = []
    for _, row in hubs.head(TOP_HUBS).iterrows():
        rows.append(
            {
                "entity_type": "hub",
                "target": row["facility"],
                "intervention": "facility/process improvement",
                "priority_basis": "highest affected-volume and structural/burden combination",
                "baseline_burden_minutes": row["burden_above_proxy_minutes"],
                "30_percent_burden_reduction_minutes": row[
                    "burden_above_proxy_minutes"
                ]
                * 0.30,
                "required_validation": "facility scan timestamps, receiving/dispatch timestamps, queue dwell, sort events, capacity proxies",
            }
        )
    for _, row in corridors.head(TOP_CORRIDORS).iterrows():
        rows.append(
            {
                "entity_type": "corridor",
                "target": f"{row['source_center']} -> {row['destination_center']}",
                "intervention": "scheduling/cutoff and corridor operating-window test",
                "priority_basis": "highest combined corridor burden and exposure ranking",
                "baseline_burden_minutes": row["burden_above_proxy_minutes"],
                "30_percent_burden_reduction_minutes": row[
                    "burden_above_proxy_minutes"
                ]
                * 0.30,
                "required_validation": "scheduled/actual departure, cutoff adherence, handoffs, missed connections, delay reasons",
            }
        )
    result = pd.DataFrame(rows).sort_values(
        ["30_percent_burden_reduction_minutes", "baseline_burden_minutes"],
        ascending=[False, False],
    )
    result.insert(0, "rank", range(1, len(result) + 1))
    return result.head(3)


def write_report(
    hubs,
    corridors,
    scenarios,
    recommendations,
    uncertainty,
    top_three,
    totals,
):
    top_hubs = hubs.head(TOP_HUBS)
    chronic = corridors[corridors["chronically_delayed"]].head(15)
    lines = [
        "# Phase 9 Intervention and Impact Analysis",
        "",
        "## Scope",
        "",
        "- Priority hubs: `IND421302AAG`, `IND712311AAA`, `IND600056AAB`, `IND395023AAA`, and `IND462022AAA`.",
        "- Priority corridors: the top combined corridor priorities from Phase 8.",
        "- Observed data: validated canonical OD-leg observations and the Phase 5 training-history graph.",
        "- No ML predictions, SLA fields, capacity fields, cost fields, or revenue fields are used.",
        "",
        "## Observed Exposure",
        "",
        f"- Canonical OD legs: {totals['od_legs']:,}.",
        f"- Proxy-delayed OD legs: {totals['delayed_legs']:,} ({totals['delayed_rate']:.2%}).",
        f"- Total above-proxy burden: {totals['burden_minutes']:,.1f} minutes.",
        "",
        "| Hub | Affected OD legs | Burden min | Median ratio | P90 ratio | Betweenness | In/Out degree |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for _, row in top_hubs.iterrows():
        lines.append(
            f"| `{row['facility']}` | {int(row['affected_od_leg_volume']):,} | "
            f"{row['burden_above_proxy_minutes']:,.1f} | {row['median_delay_ratio']:.3f} | "
            f"{row['p90_delay_ratio']:.3f} | {row['betweenness_centrality']:.6f} | "
            f"{row['in_degree']}/{row['out_degree']} |"
        )
    lines.extend(
        [
            "",
            "| Corridor | OD legs | Burden min | Median ratio | P90 ratio | Delayed rate |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for _, row in corridors.head(TOP_CORRIDORS).iterrows():
        lines.append(
            f"| `{row['source_center']} -> {row['destination_center']}` | "
            f"{int(row['od_leg_volume']):,} | {row['burden_above_proxy_minutes']:,.1f} | "
            f"{row['median_delay_ratio']:.3f} | {row['p90_delay_ratio']:.3f} | "
            f"{row['delayed_rate']:.2%} |"
        )
    lines.extend(
        [
            "",
            "## Scenario Method",
            "",
            "All scenario results are assumptions, not observed outcomes. The burden scenario removes 10%, 20%, or 30% of the measured above-proxy burden. The gap scenario reduces each leg's positive actual-minus-OSRM gap by the same percentage and recomputes the proxy flag.",
            "",
            "## Scenario Results",
            "",
            "| Entity | Target | Reduction | Baseline legs | Baseline burden min | Burden reduced min | Proxy-delayed legs avoided | Proxy rate after gap scenario |",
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
            "## Intervention Categories and Required Validation",
            "",
            "| Entity | Target | Category | Evidence | Recommendation | Support | Required data |",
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
            "## Uncertainty and Assumptions",
            "",
            "| Item | Limitation | Impact | Required validation data |",
            "|---|---|---|---|",
        ]
    )
    for _, row in uncertainty.iterrows():
        lines.append(
            f"| {row['item']} | {row['assumption_or_limitation']} | "
            f"{row['impact']} | {row['validation_data_needed']} |"
        )
    lines.extend(
        [
            "",
            "## Top Three Recommendations for Network Operations",
            "",
            "The ranking below is by estimated 30% burden reduction opportunity. These opportunities overlap when a hub and one of its corridors are both listed; their burden reductions must not be added without a deduplication analysis.",
            "",
            "| Rank | Entity | Intervention | Baseline burden min | 30% scenario reduction min | Priority basis |",
            "|---:|---|---|---:|---:|---|",
        ]
    )
    for _, row in top_three.iterrows():
        lines.append(
            f"| {int(row['rank'])} | `{row['entity_type']}: {row['target']}` | "
            f"{row['intervention']} | {row['baseline_burden_minutes']:,.1f} | "
            f"{row['30_percent_burden_reduction_minutes']:,.1f} | {row['priority_basis']} |"
        )
    lines.extend(
        [
            "",
            "## Financial Impact Boundary",
            "",
            "Revenue-at-risk cannot be defensibly calculated from this dataset. A later business-impact analysis requires shipment value, margin, SLA penalty, cancellation/retention outcomes, and intervention cost. With those fields, estimate attributable financial impact using affected shipment volume, validated causal delay reduction, loss/penalty per shipment, and uncertainty bounds from a controlled pilot.",
            "",
            "## Recommendation",
            "",
            "Proceed to operational intervention analysis for the top three recommendations, beginning with a data-collection and pilot-design stage. Do not interpret the scenarios as guaranteed savings, capacity release, or SLA improvement.",
        ]
    )
    (OUTPUT_DIR / "phase9_intervention_report.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def main():
    phase8 = load_phase8_module()
    frame = pd.read_csv(INPUT_PATH)
    edges = pd.read_csv(TRAINING_EDGES_PATH)
    graph = phase8.build_training_graph(edges)
    full_corridors, ranked_corridors = phase8.corridor_statistics(frame)
    ranked_hubs = phase8.hub_statistics(frame, graph, full_corridors)
    scenarios = phase8.scenario_rows(frame, ranked_hubs, ranked_corridors)
    recommendations = phase8.intervention_recommendations(
        frame, ranked_hubs, ranked_corridors
    )
    uncertainty = phase8.uncertainty_table()
    top_three = top_three_interventions(
        scenarios, ranked_hubs, ranked_corridors
    )

    ranked_hubs.to_csv(OUTPUT_DIR / "priority_hub_exposure.csv", index=False)
    ranked_corridors.to_csv(
        OUTPUT_DIR / "priority_corridor_exposure.csv", index=False
    )
    scenarios.to_csv(OUTPUT_DIR / "intervention_scenarios.csv", index=False)
    recommendations.to_csv(
        OUTPUT_DIR / "intervention_recommendations.csv", index=False
    )
    uncertainty.to_csv(OUTPUT_DIR / "uncertainty_assumptions.csv", index=False)
    top_three.to_csv(OUTPUT_DIR / "top_three_interventions.csv", index=False)

    delay_ratio = frame[TARGET] / frame[OSRM]
    burden = np.maximum(frame[TARGET] - PROXY_THRESHOLD * frame[OSRM], 0.0)
    totals = {
        "od_legs": int(len(frame)),
        "delayed_legs": int((delay_ratio > PROXY_THRESHOLD).sum()),
        "delayed_rate": float((delay_ratio > PROXY_THRESHOLD).mean()),
        "burden_minutes": float(burden.sum()),
    }
    metadata = {
        "phase": 9,
        "proxy_threshold": PROXY_THRESHOLD,
        "scenario_reduction_rates": SCENARIO_RATES,
        "scenario_types": {
            "burden": "proportional reduction in above-proxy burden",
            "gap": "proportional reduction in positive actual-minus-OSRM gap followed by proxy recomputation",
        },
        "observed_statistics_source": "validated Phase 5 canonical OD-leg dataset",
        "structural_statistics_source": "Phase 5 training-history graph",
        "model_derived_estimates_used": False,
        "revenue_impact_calculable": False,
        "totals": totals,
    }
    (OUTPUT_DIR / "phase9_metadata.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )
    phase8.make_visualizations(ranked_hubs, ranked_corridors, graph)
    write_report(
        ranked_hubs,
        ranked_corridors,
        scenarios,
        recommendations,
        uncertainty,
        top_three,
        totals,
    )
    print(json.dumps(metadata, indent=2))
    print("Intervention analysis: PASS")


if __name__ == "__main__":
    main()
