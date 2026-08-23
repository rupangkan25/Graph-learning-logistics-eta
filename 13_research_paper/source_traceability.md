# Source Traceability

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
