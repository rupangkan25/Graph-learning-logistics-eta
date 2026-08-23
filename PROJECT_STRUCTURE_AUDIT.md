# Project Structure and Documentation Audit

**Audit date:** 22 August 2026  
**Scope:** repository root  
**Audit type:** Read-only repository and documentation review  
**Analytical outputs modified:** None

## Verdict

**PASS WITH FIXES**

The validated analytical pipeline and Phase 12 application are present and broadly organized by phase. Every Phase 1–10 script exists and has generated artifacts. However, the repository is not yet a clean single-source-of-truth project because documentation versions, phase numbering, completion status, duplicate artifacts, and root-level project guidance are unresolved.

## Current Directory Tree

The tree below omits `12_network_intelligence_app/node_modules/` and generated `dist/` internals because they are build/dependency directories.

```text
repository-root/
├── 01_data_audit.py
├── 02_canonical_od_leg_pipeline.py
├── 03_osrm_baseline.py
├── 04_conventional_ml.py
├── 05_graph_features.py
├── 06_node2vec.py
├── 07_graphsage.py
├── 08_network_bottlenecks.py
├── 09_intervention_analysis.py
├── 10_route_type_decision_framework.py
├── delivery_data.csv
├── canonical_od_legs_phase1.csv
├── phase1_audit_summary.csv
├── __pycache__/
├── Delhivery_Graph_ETA_Documentation_Pack/
│   ├── 01_Project_Charter_PRD.md
│   ├── 02_Data_Dictionary_and_Assumptions.md
│   ├── 03_ML_Research_and_Experiment_Plan.md
│   ├── 04_Technical_Design.md
│   └── 05_Execution_and_Verification_Plan.md
├── Delhivery_Phase1_Updated_Documentation/
│   ├── 01_Project_Charter_PRD.md
│   ├── 02_Data_Dictionary_and_Assumptions.md
│   ├── 03_ML_Research_and_Experiment_Plan.md
│   ├── 04_Technical_Design.md
│   ├── 05_Execution_and_Verification_Plan.md
│   └── 06_Phase_1_Data_Audit_Report.md
├── phase2_outputs/
├── phase3_outputs/
├── phase4_outputs/
├── phase5_outputs/
├── phase6_outputs/
├── phase7_outputs/
├── phase8_outputs/
├── phase9_outputs/
├── phase10_outputs/
├── 11_strategy_memo/
│   └── Delhivery_Network_Operations_Strategy_Memo.md
└── 12_network_intelligence_app/
    ├── index.html
    ├── package.json
    ├── package-lock.json
    ├── README.md
    ├── verification_report.md
    ├── src/
    ├── public/data/
    ├── screenshots/
    ├── dist/
    └── node_modules/
```

## Phase Script and Output Coverage

| Script | Expected role | Output/report coverage | Finding |
|---|---|---|---|
| `01_data_audit.py` | Phase 1 audit and canonical source artifact | `canonical_od_legs_phase1.csv`, `phase1_audit_summary.csv`, plus the Phase 1 report in the updated documentation directory | Covered, but Phase 1 has no dedicated `phase1_outputs/` directory and the script does not emit the Markdown report itself |
| `02_canonical_od_leg_pipeline.py` | Phase 2 modeling dataset | `phase2_outputs/` contains modeling CSV, feature dictionary, leakage audit, split summary, and validation report | Covered |
| `03_osrm_baseline.py` | Phase 3 baseline | `phase3_outputs/` contains metrics, report, error analysis, and ratio distribution | Covered |
| `04_conventional_ml.py` | Phase 4 CatBoost baseline | `phase4_outputs/` contains model, metrics, predictions, comparison, error analysis, feature importance, residual summary, and report | Covered |
| `05_graph_features.py` | Phase 5 graph construction and graph-feature models | `phase5_outputs/` contains graph data, graph metrics, models, predictions, visualizations, audits, comparisons, and report | Covered |
| `06_node2vec.py` | Phase 6 learned graph representation | `phase6_outputs/` contains embeddings, models, predictions, sensitivity analysis, metrics, metadata, and report | Covered |
| `07_graphsage.py` | Phase 7 GraphSAGE evaluation | `phase7_outputs/` contains checkpoint, embeddings, predictions, metrics, comparison, feature dictionary, leakage audit, and report | Covered |
| `08_network_bottlenecks.py` | Phase 8 bottleneck and corridor intelligence | `phase8_outputs/` contains rankings, scenarios, recommendations, metadata, visualizations, and report | Covered |
| `09_intervention_analysis.py` | Phase 9 intervention analysis | `phase9_outputs/` contains exposure tables, scenarios, recommendations, metadata, visualizations, and report | Covered |
| `10_route_type_decision_framework.py` | Phase 10 FTL vs Carting framework | `phase10_outputs/` contains matched analysis, framework, uncertainty, model predictions, metadata, and report | Covered |

## Phase 11 and Phase 12 Coverage

- Phase 11 Strategy Memo is present at `11_strategy_memo/Delhivery_Network_Operations_Strategy_Memo.md`.
- Phase 12 application is present at `12_network_intelligence_app/`.
- The app has its own `README.md` and `verification_report.md`.
- The app is structurally separated from analytical scripts and primary outputs.
- The app contains read-only copies of selected analytical artifacts under `public/data`.
- The app also contains generated `dist/data` copies and `node_modules`, which are build/dependency material rather than source-of-truth analytical outputs.

## Documentation Audit

### Six-file documentation set

The six expected updated documentation files are present in:

`Delhivery_Phase1_Updated_Documentation/`

The files are:

1. `01_Project_Charter_PRD.md`
2. `02_Data_Dictionary_and_Assumptions.md`
3. `03_ML_Research_and_Experiment_Plan.md`
4. `04_Technical_Design.md`
5. `05_Execution_and_Verification_Plan.md`
6. `06_Phase_1_Data_Audit_Report.md`

### Duplicate documentation pack

`Delhivery_Graph_ETA_Documentation_Pack/` contains an earlier five-file documentation pack. All five corresponding files differ from the updated versions.

The earlier pack is stale relative to the completed project. Examples:

- It describes the project as pre-execution.
- It reports approximate counts such as `~1,500 facilities` rather than the validated `1,657`.
- Its execution checklist remains unchecked.
- It treats GraphSAGE and the dashboard as optional future work.

The updated pack is more authoritative for Phase 1–2, but it is also stale relative to the completed Phase 3–12 work.

### Status and phase-number inconsistencies

The updated documentation still contains completion states from the Phase 1–2 handoff:

- `01_Project_Charter_PRD.md` through `04_Technical_Design.md` state “Phase 1 validated; Phase 2 canonical pipeline contract frozen”.
- `05_Execution_and_Verification_Plan.md` states “Phase 2 canonical OD-leg modeling pipeline complete; Phase 3 pending”.
- Its Phase 3–11 checklists remain unchecked even though corresponding scripts and outputs exist.

The documented phase labels also do not match the implemented scripts and later project handoffs:

| Implemented script/output | Current documentation label | Later validated project label |
|---|---|---|
| `08_network_bottlenecks.py` / `phase8_outputs` | Phase 8 Network Operations | Phase 8 Network Bottleneck & Corridor Intelligence |
| `09_intervention_analysis.py` / `phase9_outputs` | Phase 9 FTL vs Carting in the updated execution plan | Phase 9 Intervention and Impact Analysis |
| `10_route_type_decision_framework.py` / `phase10_outputs` | Phase 10 Impact Simulation in the updated execution plan | Phase 10 FTL vs Carting Decision Framework |

This is a material documentation problem because a reader following the updated execution plan can map the wrong analysis to the wrong phase number.

### Results consistency

The validated headline results found in the Strategy Memo and phase reports are internally consistent:

| Result | Validated value |
|---|---:|
| OSRM MAE | 107.7577 minutes |
| CatBoost MAE | 42.2770 minutes |
| CatBoost + engineered graph MAE | 37.2344 minutes |
| CatBoost + Node2Vec MAE | 36.8036 minutes |
| GraphSAGE MAE | 35.8545 minutes |
| GraphSAGE ±15% accuracy | 48.201% |
| Raw observations | 144,867 |
| Canonical OD legs | 26,369 |
| Facilities | 1,657 |
| Directed OD pairs | 2,783 |
| Matched FTL/Carting OD pairs | 23 |

No contradictory numeric result was found among the phase reports and Strategy Memo. The primary stale risk is documentation status and phase naming, not the frozen metric values.

## README Coverage

| Location | README status | Assessment |
|---|---|---|
| Project root | Missing | High-priority gap. There is no single entry point describing the complete project, phase sequence, validated results, commands, or artifact locations |
| Analytical phase directories | No README files | Acceptable only if the root README and phase reports provide navigation; currently there is no root index |
| `12_network_intelligence_app/` | Present | Good local app setup and scope documentation |
| `12_network_intelligence_app/verification_report.md` | Present | Good application verification record, but it is not a repository-wide verification record |

The current app README accurately describes the app and its static artifact approach. It does not substitute for a root project README.

## Model Artifact Discoverability

Model artifacts are present and discoverable:

- CatBoost: `phase4_outputs/catboost_actual_time.cbm`
- Engineered graph models: three `.cbm` files in `phase5_outputs/`
- Node2Vec-enhanced CatBoost models: three `.cbm` files in `phase6_outputs/`
- GraphSAGE checkpoint: `phase7_outputs/graphsage_actual_time.pt`

Associated metric JSONs, predictions, feature dictionaries, and reports are present for each model family.

One reproducibility limitation remains: there is no root model manifest mapping each artifact to its exact feature set, training script, split, parameters, and source hash. Some of this information is available inside JSON/report files, but it is not centralized.

## Duplicate and Stale Artifacts

### Identical duplicate Phase 8/9 outputs

The following Phase 9 files are byte-for-byte identical to Phase 8 files:

- `phase8_outputs/hub_rankings.csv` = `phase9_outputs/priority_hub_exposure.csv`
- `phase8_outputs/corridor_rankings_priority.csv` = `phase9_outputs/priority_corridor_exposure.csv`
- `phase8_outputs/intervention_scenarios.csv` = `phase9_outputs/intervention_scenarios.csv`
- `phase8_outputs/intervention_recommendations.csv` = `phase9_outputs/intervention_recommendations.csv`
- `phase8_outputs/uncertainty_assumptions.csv` = `phase9_outputs/uncertainty_assumptions.csv`
- `phase8_outputs/corridor_exposure_burden.png` = `phase9_outputs/corridor_exposure_burden.png`
- `phase8_outputs/top_hub_network.png` = `phase9_outputs/top_hub_network.png`
- `phase8_outputs/top_hub_priority.png` = `phase9_outputs/top_hub_priority.png`

These are not numerically conflicting, but they create multiple apparent sources of truth. The phase scripts intentionally reproduce/copy some Phase 8 inputs into Phase 9 outputs; the organization should document which copy is canonical.

### Multiple canonical-looking datasets

The repository contains several valid but different data layers:

- Root `canonical_od_legs_phase1.csv`: 26,369 canonical rows with broad Phase 1 audit fields.
- `phase2_outputs/canonical_od_leg_modeling.csv`: 26,369 rows with the frozen modeling contract.
- `phase5_outputs/canonical_od_leg_graph_features.csv`: Phase 2 data plus engineered graph features.
- `phase6_outputs/canonical_od_leg_node2vec_features.csv`: Phase 5 data plus Node2Vec features.

These are different pipeline stages, not accidental duplicates. They need explicit “source of truth by phase” documentation so they are not confused.

### Application copies

The Phase 12 app contains static copies of analytical artifacts in `public/data`, with generated copies under `dist/data`. These are expected for a static frontend but can drift from upstream outputs if the upstream files are regenerated and the app data is not recopied.

### Generated and environment artifacts

- Root `__pycache__/` contains compiled Python artifacts.
- `12_network_intelligence_app/node_modules/` contains installed dependencies.
- `12_network_intelligence_app/dist/` contains generated build output.

These should be excluded from a source release or clearly marked as generated.

## Reproducibility Issues

1. **No root README or project index.** There is no single command map for running Phases 1–10, locating inputs, or understanding the validated phase sequence.
2. **No root environment lock for Python.** The project has no `requirements.txt`, `environment.yml`, `pyproject.toml`, or equivalent dependency specification for the analytical scripts.
3. **No centralized run manifest.** There is no manifest containing script version, input hash, output hash, timestamp, feature contract, split definition, and model parameters for each phase.
4. **No repository version-control metadata.** The project root is not a Git repository, so provenance and change review are not tracked at the project root.
5. **Documentation status is stale.** The updated plan still says Phase 3 is pending and leaves later phases unchecked.
6. **Phase numbering is inconsistent.** The updated execution plan labels Phase 9/10 differently from the implemented scripts and validated outputs.
7. **Phase 1 report ownership is split.** The Phase 1 script emits CSV outputs, while the main Markdown audit report resides in the documentation directory.
8. **App artifact synchronization is manual.** The app’s `public/data` copies are not generated by a documented sync command or checked against hashes.
9. **Model discovery is decentralized.** A reader must inspect multiple JSON files and reports to determine which model is primary, which Node2Vec dimension was validation-selected, and which GraphSAGE checkpoint is selected.
10. **The exact complete-project run order is implicit.** Script naming suggests order, but the repository does not provide a verified end-to-end runner or a clean environment setup.

## Recommended Organization Changes

Do not make these changes as part of this audit; they are recommendations for a later controlled cleanup.

1. Add a root `README.md` covering:
   - project purpose and evidence boundaries;
   - validated Phase 1–12 status;
   - exact frozen metrics;
   - phase-to-script-to-output map;
   - analytical and app run commands;
   - source-of-truth rules.
2. Designate `Delhivery_Phase1_Updated_Documentation/` as the authoritative Phase 1 documentation set and archive or clearly label `Delhivery_Graph_ETA_Documentation_Pack/` as superseded.
3. Create a current project status document that reconciles the six Phase 1 documents with Phases 2–12. Update statuses and phase labels only after reviewing the validated reports.
4. Add a `manifests/` directory containing:
   - phase artifact manifest;
   - model manifest;
   - input/output SHA-256 hashes;
   - selected feature sets and split counts;
   - generation timestamps and script versions.
5. Add a Python dependency specification and a separate frontend dependency record, retaining `package-lock.json` for the app.
6. Add a documented app data-sync script that copies validated artifacts into `12_network_intelligence_app/public/data` and records source hashes.
7. Clarify canonical artifact ownership:
   - Phase 1 root canonical data;
   - Phase 2 frozen modeling data;
   - Phase 5 graph-feature data;
   - Phase 6 Node2Vec data;
   - Phase 7 GraphSAGE checkpoint and embeddings.
8. Avoid duplicating identical Phase 8/9 files, or add a README in each output directory stating whether a file is generated locally, inherited, or canonical.
9. Exclude `__pycache__/`, `node_modules/`, and `dist/` from source archives and version control.
10. Add a root-level validation command that checks required scripts, reports, model files, output hashes, and headline metrics without retraining.

## Audit Conclusion

The project has a complete analytical artifact trail from the raw dataset through the Phase 11 memo and Phase 12 app. The frozen results are discoverable and numerically consistent across reports. The repository should not yet be treated as fully production-ready documentation because the stale original documentation pack, stale completion statuses, phase-number mismatch, missing root README, duplicate phase outputs, and missing reproducibility manifest can cause a new analyst or operator to follow the wrong source or procedure.

**Final verdict: PASS WITH FIXES.**
