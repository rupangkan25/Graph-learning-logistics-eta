# Graph Learning for Network-Aware ETA Prediction

## Abstract
Routing engines provide a physically grounded estimate of journey time, but observed operational travel time can differ materially from that estimate. This applied study evaluates whether prediction-time operational context and network structure add useful information beyond an OSRM baseline and conventional tabular machine learning. On a frozen, chronological and trip-disjoint test split of 7,421 canonical OD legs, OSRM achieved a mean absolute error (MAE) of 107.7577 minutes. CatBoost reduced MAE to 42.2770; adding engineered graph features reduced it to 37.2344; Node2Vec reached 36.8036; and the selected GraphSAGE candidate reached 35.8545. GraphSAGE was strongest on MAE, median absolute error, and within-±15% accuracy, while Node2Vec retained an advantage on RMSE and upper-tail error metrics. A second analytical layer ranked facilities and corridors for operational investigation and evaluated hypothetical burden-reduction scenarios. Route-type evidence remained insufficient for a confident FTL-versus-Carting recommendation. The findings support a network-aware ETA intelligence layer for investigation and monitored pilots, not a causal or live production system.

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
OSRM is evaluated without model training on the held-out test rows. Its MAE is 107.7577 minutes, RMSE is 248.1440, median absolute error is 39.0000, P90 absolute error is 217.0000, P95 absolute error is 494.0000, and within-±15% accuracy is 4.38%. The median actual/OSRM ratio is 2.0000; the mean is 2.6171. Figure 10 shows the heavy right tail of this ratio.

![Figure 10. Actual-to-routing time ratio distribution.](figures/fig10_osrm_ratio_distribution.png)

### 4.2 CatBoost ETA Model
The selected conventional ML candidate is CatBoost depth 8, trained only on the frozen Phase 2 prediction-time feature set. On the test split it reaches MAE 42.2770 minutes and within-±15% accuracy 36.60%. This establishes the non-graph benchmark for incremental comparisons.

### 4.3 Graph Construction and Engineered Features
The full graph contains 1657 facilities and 2783 directed edges. The training-history graph contains 1539 facilities and 2388 directed edges. Structural features include in-degree, out-degree, betweenness, and clustering. Historical corridor features are computed using earlier training observations only.

### 4.4 Node2Vec Representation Learning
Node2Vec uses directed random walks and skip-gram negative sampling on the training-history graph. The main representation has 32 dimensions and 552,774 generated skip-gram pairs. The 32-dimensional test MAE is 36.8036; dimension sensitivity is reported in Figure 12 and Table 4. Dimension selection is based on validation, while the 16- and 64-dimensional test results are sensitivity results.

### 4.5 GraphSAGE Model
The selected GraphSAGE candidate is `graphsage_hidden32`, with two layers and separate incoming/outgoing mean aggregation. The OD-leg representation combines source and destination embeddings with their absolute difference and elementwise product. Test MAE is 35.8545 minutes and within-±15% accuracy is 48.20%. GraphSAGE has 55,849 trainable parameters. Unseen facilities use an inductive default representation.

## 5. Experimental Design and Results
All model comparisons use the same frozen test split after model selection. Table 2 reports MAE, RMSE, median absolute error, P90, P95, and within-±15% accuracy. Figure 2 shows the reduction in typical absolute error; Figure 3 shows the tolerance-band accuracy. GraphSAGE is best on MAE, median absolute error, and within-±15% accuracy. Node2Vec remains better on RMSE, P90, and P95, so the result is a trade-off rather than universal GraphSAGE dominance.

![Figure 2. Held-out test-set MAE progression.](figures/fig02_mae_progression.png)

![Figure 3. Held-out test-set within-±15% accuracy.](figures/fig03_accuracy_progression.png)

![Figure 4. Routing baseline and GraphSAGE error comparison.](figures/fig04_error_comparison.png)

![Figure 11. Top feature importance in the all-engineered-graph CatBoost model.](figures/fig11_feature_importance.png)

## 6. Example Journey Interpretation
For an illustrative held-out row selected from the existing predictions because the network-aware estimate most reduces absolute error relative to OSRM, OSRM is 1323.0 minutes, GraphSAGE is 3416.5 minutes, and observed actual time is 3372.0 minutes. This example is descriptive and is not a new aggregate metric.

![Figure 13. Illustrative held-out journey comparison.](figures/fig13_eta_example.png)

## 7. Network Bottleneck Analysis
The network layer uses a diagnostic delay proxy: actual travel time greater than 1.20 times OSRM time. Observed burden is `max(actual_time − 1.20 × osrm_time, 0)`. The proxy is an analytical device for identifying patterns, not an SLA or causal label. Across canonical OD legs, 25,005 of 26,369 were above the proxy and total burden was 2,436,147.8 minutes.

The hub ranking combines structural importance, affected journey volume, burden, and chronicity. A facility is therefore an investigation priority, not a proven root cause.

| Rank | Facility | Recorded journeys | Burden (min) | Median actual/routing | Connections | Brokerage |
|---:|---|---:|---:|---:|---:|---:|
| 1 | Facility 421302 | 1,404 | 257,908.6 | 2.283× | 53 | 0.0536 |
| 2 | Facility 712311 | 481 | 181,146.4 | 2.611× | 37 | 0.0869 |
| 3 | Facility 600056 | 541 | 49,097.2 | 1.923× | 36 | 0.0415 |
| 4 | Facility 395023 | 174 | 45,892.4 | 1.882× | 15 | 0.0109 |
| 5 | Facility 462022 | 266 | 66,673.0 | 2.217× | 21 | 0.0234 |

![Figure 5. Observed directed network structure.](figures/fig05_network_structure.png)

![Figure 6. Hub exposure versus burden.](figures/fig06_hub_exposure_burden.png)

Priority routes are ranked using the validated Phase 8 corridor methodology:

| Rank | Route between facilities | Recorded journeys | Burden (min) | Typical actual/routing | Priority score |
|---:|---|---:|---:|---:|---:|
| 1 | Facility 000000 → Facility 160002 | 58 | 15,957.6 | 2.205× | 0.875 |
| 2 | Facility 400072 → Facility 421302 | 99 | 5,526.8 | 2.727× | 0.870 |
| 3 | Facility 847226 → Facility 842001 | 21 | 13,516.2 | 8.976× | 0.866 |
| 4 | Facility 000000 → Facility 712311 | 48 | 45,887.6 | 2.032× | 0.865 |
| 5 | Facility 400072 → Facility 421302 | 63 | 4,069.0 | 2.958× | 0.863 |
| 6 | Facility 421302 → Facility 401104 | 78 | 3,977.0 | 2.756× | 0.861 |
| 7 | Facility 160002 → Facility 000000 | 66 | 13,063.8 | 1.991× | 0.859 |
| 8 | Facility 421302 → Facility 411033 | 72 | 7,707.4 | 2.196× | 0.858 |
| 9 | Facility 000000 → Facility 562132 | 66 | 71,657.0 | 1.899× | 0.858 |
| 10 | Facility 000000 → Facility 131028 | 92 | 9,156.0 | 2.074× | 0.857 |

![Figure 7. Priority corridor burden.](figures/fig07_corridor_burden.png)

## 8. Intervention Scenario Analysis
The intervention layer applies proportional 10%, 20%, and 30% reductions to measured burden for selected facilities or corridors. For example, the top-ranked hub has baseline burden 257,908.6 minutes; the 30% scenario removes 77,372.6 minutes under the stated assumption. These are scenario calculations, not savings forecasts, causal effects, or revenue recovery estimates. Hub and corridor burdens can overlap and must not be summed without deduplication.

![Figure 8. Hypothetical intervention scenarios.](figures/fig08_intervention_scenarios.png)

## 9. FTL versus Carting Decision Analysis
The dataset contains 13,940 FTL observations and 12,429 Carting observations, but only 23 same-OD pairs contain both route types. The equal-pair-weighted observed difference is 3.0955 minutes for FTL minus Carting, with a bootstrap 95% interval from -5.7781 to 13.7972 minutes. The GraphSAGE model-derived contrast is 13.9380 minutes for FTL minus Carting, favoring Carting in the conditional model contrast.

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
