# Result Traceability

| Claim | Phase | Artifact | Source metric/result |
|---|---|---|---|
| 144,867 raw observations and 26,369 canonical OD legs | 1 | `Delhivery_Phase1_Updated_Documentation/06_Phase_1_Data_Audit_Report.md` | Dataset audit totals |
| Chronological, trip-disjoint evaluation | 2 | `phase2_outputs/pipeline_validation_report.md`, `train_validation_test_summary.csv` | 14,999 train / 3,949 validation / 7,421 test |
| OSRM baseline | 3 | `phase3_outputs/osrm_baseline_metrics.json` | MAE 107.7577; ±15% 4.379% |
| CatBoost baseline | 4 | `phase4_outputs/catboost_metrics.json` | MAE 42.2770; ±15% 36.599% |
| Engineered graph features | 5 | `phase5_outputs/graph_model_metrics.json` | MAE 37.2344; ±15% 40.830% |
| Node2Vec | 6 | `phase6_outputs/node2vec_model_metrics.json` | MAE 36.8036; ±15% 41.100% |
| GraphSAGE | 7 | `phase7_outputs/graphsage_model_metrics.json` | MAE 35.8545; ±15% 48.201% |
| Graph structure | 5 | `phase5_outputs/graph_statistics.json` | 1,657 full nodes; 2,783 full directed edges |
| Top hub ranking | 8 | `phase8_outputs/hub_rankings.csv` | Validated composite priority ranking |
| Priority corridor ranking | 8 | `phase8_outputs/corridor_rankings_priority.csv` | Validated corridor priority score |
| Intervention scenarios | 9 | `phase9_outputs/intervention_scenarios.csv`, `top_three_interventions.csv` | 10%, 20%, 30% proportional scenarios |
| FTL versus Carting conclusion | 10 | `phase10_outputs/phase10_route_type_decision_report.md`, `phase10_outputs/route_type_uncertainty.csv` | 23 matched OD pairs; No confident recommendation |
| Integrated operational interpretation | 11 | `11_strategy_memo/Delhivery_Network_Operations_Strategy_Memo.md` | Strategy and evidence-boundary synthesis |
