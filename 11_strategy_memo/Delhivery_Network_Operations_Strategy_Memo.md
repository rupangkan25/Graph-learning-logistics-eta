# Delhivery Network Operations Strategy Memo

**To:** Head of Network Operations
**Date:** 22 August 2026
**Subject:** Network-aware ETA improvement and operational intervention priorities

## Executive Takeaway

The current OSRM estimate is a weak stand-alone ETA for this network. On the frozen test set, OSRM had a mean absolute error of **107.76 minutes** and only **4.38%** of predictions were within 15% of actual time. OSRM also materially underestimates observed time: the median actual-time-to-OSRM ratio was **2.0**.

Conventional machine learning reduced the error substantially. CatBoost reduced MAE to **42.28 minutes**, a **60.8% reduction versus OSRM**, and raised +/-15% accuracy to **36.60%**. Adding network structure and historical corridor behavior reduced MAE further to **37.23 minutes**. This is a measured incremental graph advantage, not an assumption.

The best average-accuracy candidate is GraphSAGE: **35.85-minute MAE** and **48.20% +/-15% accuracy**. Node2Vec is slightly weaker on MAE but remains better on several tail-error measures and is materially simpler to operate. The practical recommendation is to deploy GraphSAGE as the accuracy-oriented candidate while retaining Node2Vec or engineered graph features as a simpler, more tail-robust fallback.

Operations should use the intelligence layer to prioritize investigation and controlled pilots at the highest-exposure hubs and corridors. The analysis identifies where delay burden is concentrated; it does not establish root cause, capacity shortfall, SLA breach, or guaranteed savings.

## Validated ETA Progression

All results below use the same frozen train/validation/test methodology and held-out test set.

| Model | MAE (minutes) | Within +/-15% |
|---|---:|---:|
| OSRM | 107.7577 | 4.379% |
| CatBoost | 42.2770 | 36.599% |
| CatBoost + engineered graph features | 37.2344 | 40.830% |
| CatBoost + Node2Vec | 36.8036 | 41.100% |
| GraphSAGE | **35.8545** | **48.201%** |

Business interpretation:

- CatBoost explains much of the OSRM-to-actual gap using route, facility, schedule, and time information.
- Engineered graph features add **5.04 minutes of MAE improvement**, or **11.93%**, beyond CatBoost.
- Node2Vec adds a small further improvement beyond engineered graph features.
- GraphSAGE has the best MAE and +/-15% accuracy, but it is not universally superior. Node2Vec remains better on RMSE, P90, and P95 absolute error and is simpler to explain and maintain.

## Network Priorities

The Phase 8 ranking combines structural importance, affected OD-leg volume, delay burden, and chronicity. The `actual_time / osrm_time > 1.20` measure is a diagnostic proxy, not an SLA label.

| Hub | Affected legs | Burden minutes | Median ratio | P90 ratio | Structural signal | Recommended investigation |
|---|---:|---:|---:|---:|---|---|
| `IND421302AAG` | 1,404 | 257,908.6 | 2.283 | 4.683 | Degree 53; betweenness 0.0536 | Facility throughput, handoffs, receiving/dispatch timing, and operating windows |
| `IND712311AAA` | 481 | 181,146.4 | 2.611 | 6.862 | Degree 37; betweenness 0.0869 | Facility dwell, departure waves, handoffs, and corridor operating windows |
| `IND600056AAB` | 541 | 49,097.2 | 1.923 | 3.030 | Degree 36; betweenness 0.0415 | Receiving/sort flow, dispatch timing, and corridor-level concentration |
| `IND395023AAA` | 174 | 45,892.4 | 1.882 | 2.545 | Degree 15; betweenness 0.0109 | Targeted process review, especially outbound corridors |
| `IND462022AAA` | 266 | 66,673.0 | 2.217 | 4.417 | Degree 21; betweenness 0.0234 | Handoff timing, route windows, and inbound/outbound coordination |

All five hubs had a 100% rate above the diagnostic 1.20 ratio threshold in the analyzed canonical observations. That indicates persistent deviation from OSRM under this proxy; it does not prove contractual lateness or a facility root cause.

Highest-priority corridors include:

1. `IND000000ACB -> IND160002AAC`: 58 legs, 15,957.6 burden minutes, priority score 0.875.
2. `IND400072AAD -> IND421302AAG`: 99 legs, 5,526.8 burden minutes, priority score 0.870.
3. `IND847226AAA -> IND842001AAA`: 21 legs, 13,516.2 burden minutes, priority score 0.866.
4. `IND000000ACB -> IND712311AAA`: 48 legs, 45,887.6 burden minutes, priority score 0.865.
5. `IND400072AAB -> IND421302AAG`: 63 legs, 4,069.0 burden minutes, priority score 0.863.
6. `IND421302AAG -> IND401104AAA`
7. `IND160002AAC -> IND000000ACB`
8. `IND421302AAG -> IND411033AAA`
9. `IND000000ACB -> IND562132AAA`: 66 legs and the largest listed corridor burden, 71,657.0 minutes.
10. `IND000000ACB -> IND131028AAB`

Corridor priority scores combine burden, volume, chronicity, and severity. They should be used to select investigations, not to infer causality.

## Recommended Interventions

The following are ranked by hypothetical 30% reduction in measured above-proxy burden. The percentages are **scenario assumptions**, not observed or guaranteed outcomes.

| Rank | Intervention | Observed exposure | 10% scenario | 20% scenario | 30% scenario |
|---:|---|---:|---:|---:|---:|
| 1 | Facility/process investigation at `IND421302AAG` | 1,404 legs; 257,908.6 burden min | 25,790.9 min | 51,581.7 min | 77,372.6 min |
| 2 | Facility/process investigation at `IND712311AAA` | 481 legs; 181,146.4 burden min | 18,114.6 min | 36,229.3 min | 54,343.9 min |
| 3 | Scheduling/cutoff and operating-window test on `IND000000ACB -> IND562132AAA` | 66 legs; 71,657.0 burden min | 7,165.7 min | 14,331.4 min | 21,497.1 min |

The scenario analysis also recomputed the diagnostic proxy after proportionally reducing each leg's positive actual-minus-OSRM gap. For the three recommended interventions, a 30% gap reduction avoided **0, 0, and 0** proxy-delayed legs respectively. This is an important warning: reducing burden does not automatically move a leg below the 1.20 threshold.

Observed evidence supports prioritization. The scenario reductions are hypothetical. No model-derived operational savings estimate was used, and hub and corridor burdens overlap; their minutes must not be added without deduplicating OD legs.

## FTL vs Carting

**Decision: No confident recommendation.**

Only **23 of 2,783 OD pairs** contain both FTL and Carting observations. Within those matched pairs, the observed equal-pair-weighted difference was **+3.10 minutes for FTL minus Carting**, with a bootstrap 95% interval of **-5.78 to +13.80 minutes**. The interval includes zero and many pairs are highly unbalanced.

GraphSAGE produces a model-derived overall tendency toward Carting being faster by approximately **13.94 minutes**, but this is a conditional model contrast, not causal evidence. Route type should therefore remain decision support only, with `No confident recommendation` as the default until matched or controlled operational evidence is available.

## Data Boundaries

- The 1.20 ratio is a challenge-defined diagnostic proxy, not a contractual SLA.
- The data does not identify root causes such as queueing, staffing, missed handoffs, traffic, or capacity constraints.
- Facility capacity, queue dwell, scan events, scheduled/actual departures, transportation cost, shipment value, SLA penalties, and revenue outcomes are unavailable.
- Route-type evidence is sparse and confounded by OD mix.
- Scenario burden reductions are planning assumptions, not guaranteed operational outcomes.
- Revenue-at-risk and monetary savings cannot be calculated from the current dataset.

## Next Actions for Network Operations

1. Begin a focused operational data review at `IND421302AAG` and `IND712311AAA`, including receiving, sorting, dispatch, queue dwell, and handoff timestamps.
2. Instrument the highest-priority corridors, beginning with `IND000000ACB -> IND562132AAA`, for scheduled/actual departure, cutoff adherence, missed connections, and delay reasons.
3. Design controlled pilots for facility-process and scheduling interventions; measure actual delay reduction, substitution effects, service impact, and implementation cost.
4. Collect shipment value, margin, SLA commitment/penalty, cancellation, route cost, and capacity data before attempting financial impact or time-cost optimization.
5. Deploy the graph-enhanced ETA candidate in a monitored setting, comparing GraphSAGE against the simpler Node2Vec or engineered-graph fallback by average error, tail error, coverage, drift, and operational interpretability.

## Source-to-Claim Traceability

| Memo claim or recommendation | Supporting artifact |
|---|---|
| 144,867 raw observations, 14,817 trips, 26,369 canonical OD legs, 1,657 facilities, 2,783 directed OD pairs | [06_Phase_1_Data_Audit_Report.md](../Delhivery_Phase1_Updated_Documentation/06_Phase_1_Data_Audit_Report.md) |
| Frozen target, prediction-time feature contract, leakage boundaries, and temporal split | [01_Project_Charter_PRD.md](../Delhivery_Phase1_Updated_Documentation/01_Project_Charter_PRD.md), [pipeline_validation_report.md](../phase2_outputs/pipeline_validation_report.md), [train_validation_test_summary.csv](../phase2_outputs/train_validation_test_summary.csv) |
| OSRM MAE 107.7577 and +/-15% accuracy 4.379% | [osrm_baseline_metrics.json](../phase3_outputs/osrm_baseline_metrics.json) |
| CatBoost MAE 42.2770 and +/-15% accuracy 36.599% | [catboost_metrics.json](../phase4_outputs/catboost_metrics.json) |
| Engineered graph model MAE 37.2344 and +/-15% accuracy 40.830% | [graph_model_metrics.json](../phase5_outputs/graph_model_metrics.json), [phase5_graph_report.md](../phase5_outputs/phase5_graph_report.md) |
| Node2Vec MAE 36.8036 and +/-15% accuracy 41.100%; tail-metric comparison | [node2vec_model_metrics.json](../phase6_outputs/node2vec_model_metrics.json), [phase6_node2vec_report.md](../phase6_outputs/phase6_node2vec_report.md) |
| GraphSAGE MAE 35.8545 and +/-15% accuracy 48.201%; Node2Vec tail advantage and complexity trade-off | [graphsage_model_metrics.json](../phase7_outputs/graphsage_model_metrics.json), [phase7_graphsage_report.md](../phase7_outputs/phase7_graphsage_report.md) |
| Top five hubs, structural metrics, corridor priorities, burden, and affected exposure | [phase8_network_bottleneck_report.md](../phase8_outputs/phase8_network_bottleneck_report.md), [hub_rankings.csv](../phase8_outputs/hub_rankings.csv), [corridor_rankings_priority.csv](../phase8_outputs/corridor_rankings_priority.csv) |
| 10/20/30% intervention scenarios and top three recommendations | [phase9_intervention_report.md](../phase9_outputs/phase9_intervention_report.md), [intervention_scenarios.csv](../phase9_outputs/intervention_scenarios.csv), [top_three_interventions.csv](../phase9_outputs/top_three_interventions.csv) |
| FTL/Carting matched-OD result, uncertainty, model-derived Carting tendency, and no-confidence decision | [phase10_route_type_decision_report.md](../phase10_outputs/phase10_route_type_decision_report.md), [matched_od_route_type_analysis.csv](../phase10_outputs/matched_od_route_type_analysis.csv), [route_type_uncertainty.csv](../phase10_outputs/route_type_uncertainty.csv) |
