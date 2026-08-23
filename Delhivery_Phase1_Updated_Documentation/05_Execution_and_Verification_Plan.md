# Execution & Verification Plan
## Delhivery Graph-Enhanced ETA Intelligence

**Status:** Phase 2 canonical OD-leg modeling pipeline complete; Phase 3 pending  
**Version:** 1.1  
**Date:** 22 August 2026

## 1. Execution Principles

1. Establish a simple baseline before complex modeling.
2. Validate the data before trusting model results.
3. Freeze evaluation methodology before comparing models.
4. Prevent target leakage.
5. Measure graph contribution rather than assuming it.
6. Separate observed facts from model estimates and assumptions.
7. Translate technical findings into operational decisions.
8. Treat the OD leg, not `trip_uuid`, as the canonical predictive unit.

## 2. Work Breakdown

### Phase 0 — Documentation
- [x] Project Charter / PRD
- [x] Data Dictionary & Assumptions
- [x] ML Experiment Plan
- [x] Technical Design
- [x] Execution & Verification Plan

### Phase 1 — Data Audit
- [x] Load and profile dataset
- [x] Verify row/trip counts
- [x] Identify canonical OD legs
- [x] Inspect missingness
- [x] Check exact and structured duplicates
- [x] Validate timestamps
- [x] Validate duration relationships
- [x] Inspect outliers
- [x] Verify train/test trip separation
- [x] Audit leakage risks
- [x] Determine prediction-time canonical observation rule
- [x] Verify graph-observation independence requirements
- [x] Document exclusions and unresolved decisions

**Done when:** data-quality report exists and exclusions are documented.

### Phase 2 — Canonical Data Pipeline
- [x] Define raw-observation representation
- [x] Implement OD-leg identification
- [x] Define prediction-time canonical observation
- [x] Define OD-leg target
- [x] Build reproducible transformations
- [x] Add temporal features
- [x] Validate aggregation
- [x] Validate fallback handling for missing cutoff timestamps
- [x] Validate leakage blacklist

**Done when:** one reproducible pipeline generates the canonical OD-leg modeling dataset.

Phase 2 completion artifacts:
- `02_canonical_od_leg_pipeline.py`
- `phase2_outputs/canonical_od_leg_modeling.csv`
- `phase2_outputs/feature_dictionary.csv`
- `phase2_outputs/train_validation_test_summary.csv`
- `phase2_outputs/leakage_audit.csv`
- `phase2_outputs/pipeline_validation_report.md`

Phase 2 feature contract:
- Target: `actual_time`.
- Allowed: `osrm_time`, `osrm_distance`, route/OD identifiers, `is_cutoff`, and calendar features from prediction-time timestamps.
- Metadata only: `od_leg_id`, `trip_uuid`, `_raw_row_index`, `data`, `split`, and source timestamps.
- Forbidden: target-derived, post-prediction, actual-distance, segment-actual, segment-OSRM, `cutoff_factor`, `delay_ratio`, and future-observation fields.

The supplied test split is retained as the final holdout. Validation is the latest 20% of training trips by `trip_creation_time`.

### Phase 3 — OSRM Baseline
- [ ] Evaluate OSRM directly against actual OD-leg time
- [ ] Calculate MAE
- [ ] Calculate ±15% accuracy
- [ ] Analyze error distribution

**Done when:** OSRM baseline is frozen.

### Phase 4 — Conventional ML
- [ ] Establish train/validation/test
- [ ] Train CatBoost/XGBoost candidate
- [ ] Tune using validation only
- [ ] Evaluate on holdout
- [ ] Perform error analysis

**Done when:** strongest non-graph baseline is frozen.

### Phase 5 — Graph Construction
- [ ] Construct directed facility graph
- [ ] Validate node/edge counts
- [ ] Calculate corridor statistics from independent OD legs
- [ ] Calculate centrality metrics
- [ ] Visualize network

**Done when:** graph can be regenerated from raw data through the canonical OD-leg pipeline.

### Phase 6 — Graph-Feature ML
- [ ] Add structural features
- [ ] Add historical corridor features
- [ ] Re-run benchmark
- [ ] Perform ablation

**Done when:** incremental graph-feature value is measured.

### Phase 7 — Learned Graph Representation
- [ ] Train node2vec
- [ ] Add source/destination embeddings
- [ ] Benchmark
- [ ] Investigate GraphSAGE if justified

**Done when:** learned graph representation is either validated or rejected with evidence.

### Phase 8 — Network Operations
- [ ] Rank bottleneck hubs
- [ ] Rank chronic-delay corridors
- [ ] Estimate affected volume
- [ ] Identify intervention candidates

### Phase 9 — FTL vs Carting
- [ ] Analyze route-type differences
- [ ] Check confounding/selection issues
- [ ] Build decision framework
- [ ] Document cost-data limitation
- [ ] Report the extremely limited same-OD overlap

### Phase 10 — Impact Simulation
- [ ] Define top-3 intervention scenarios
- [ ] Estimate reduction in chronic delay/late-risk
- [ ] Separate assumptions from measured quantities
- [ ] Avoid unsupported revenue claims

### Phase 11 — Final Deliverables
- [ ] Clean code
- [ ] Reproducible notebooks
- [ ] Model comparison
- [ ] Graph visualizations
- [ ] FTL/Carting framework
- [ ] 1–2 page strategy memo
- [ ] Optional Streamlit dashboard

## 3. Definition of Done

### Data
- No unexplained target leakage.
- Important data-quality issues documented.
- OD-leg aggregation validated.
- Prediction-time canonical observation selection validated.
- Graph observations are independent OD legs.
- Leakage blacklist is enforced.

### ML
- OSRM baseline reported.
- Conventional ML baseline reported.
- Graph model evaluated on identical holdout.
- MAE reported.
- ±15% accuracy reported.
- Error analysis completed.

### Graph
- Graph construction reproducible.
- Centrality calculations reproducible.
- Top-5 bottleneck methodology documented.
- Edge statistics are based on independent OD legs.

### Business
- Recommendations trace to evidence.
- No invented revenue/cost figures.
- SLA proxy clearly labelled.
- Uncertainty and limitations included.
- >20% classifier is treated as secondary/optional because of class imbalance.

## 4. Verification Matrix

| Area | Verification |
|---|---|
| Data | Schema, missingness, duplicates, ranges |
| OD leg | Definition, counts, boundaries, canonical observation |
| Target | `actual_time` definition validated |
| Leakage | Feature-generation and prediction-time availability audit |
| OSRM | Direct baseline |
| ML | Holdout evaluation |
| Graph | Node/edge sanity checks and independent OD-leg aggregation |
| Graph ML | Ablation vs non-graph model |
| Bottlenecks | Independent metric sanity checks |
| FTL/Carting | Sample-size/overlap analysis |
| Impact | Assumptions explicitly recorded |
| Reproducibility | Fixed seeds/configuration |

## 5. Stop/Go Gates

### Gate 1
If the target cannot be defined cleanly at OD-leg level, stop and resolve aggregation.

### Gate 2
If OSRM has little measurable error, reconsider the value proposition.

### Gate 3
If conventional ML does not improve meaningfully, investigate data quality/features before adding graph complexity.

### Gate 4
If graph features do not add predictive value, do not force GraphSAGE into the final story.

### Gate 5
If graph ML improves prediction but is not operationally interpretable, retain simpler graph features for the business layer.

## 6. Phase 1 Decision

**GO to Phase 2 after artifact validation and feature-contract reconciliation.**

The audit established:
- 144,867 raw observations
- 14,817 unique `trip_uuid`s
- 26,369 canonical OD legs
- 1,657 facilities
- 2,783 directed OD pairs
- a usable temporally separated and trip-disjoint supplied split
- a definable prediction target
- explicit leakage constraints
- a reproducible graph construction strategy based on independent OD legs

No ML model, graph embedding, or dashboard should be implemented until the canonical OD-leg pipeline is built and validated.

## 7. Final Decision Principle

The final project should be driven by evidence:

> **Use the simplest model that demonstrates meaningful predictive and operational value.**

GraphSAGE is an option, not a predetermined conclusion.
