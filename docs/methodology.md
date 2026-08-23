# Methodology

## Target and canonical unit

The prediction target is cumulative `actual_time` at the canonical prediction-time observation. The canonical modeling unit is an observed origin-destination leg, not a raw event row and not a trip identifier.

## Leakage controls

The Phase 2 contract restricts predictive inputs to routing, route, facility, schedule, cutoff, and calendar information available at prediction time. Actual-time fields, target-derived factors, post-prediction fields, actual-distance fields, future observations, and future corridor/node statistics are excluded.

The split is chronological and trip-disjoint: 14,999 training rows, 3,949 validation rows, and 7,421 test rows. The graph uses training history only, and historical corridor features use earlier training OD legs only. Validation and test targets do not update graph features or embeddings.

## Model progression

The validated progression is OSRM, CatBoost, CatBoost with engineered graph features, Node2Vec representations, and GraphSAGE. Models are compared on the same frozen test split after model selection.

## Evaluation

Reported metrics include MAE, RMSE, median absolute error, P90 and P95 absolute error, and the share of predictions within ±15% of observed actual time. GraphSAGE has the best MAE and tolerance-band accuracy; Node2Vec retains advantages on several tail-error measures.

## Network analysis

Facilities form nodes and observed facility-to-facility movements form directed corridors. The diagnostic delay proxy is `actual_time / osrm_time > 1.20`, with burden defined as `max(actual_time - 1.20 * osrm_time, 0)`. This proxy identifies patterns for investigation; it is not an SLA or causal label.

## Intervention and route-type analysis

Intervention scenarios apply proportional 10%, 20%, and 30% reductions to observed burden. They are planning calculations, not savings forecasts or causal effects. FTL versus Carting uses matched same-OD evidence and a model-derived contrast, but the validated conclusion is **No confident recommendation**.
