# Phase 10 FTL vs Carting Decision Framework

## Scope and Contract

- Target: `actual_time`.
- Matched evidence: same `source_center -> destination_center` OD pairs with both FTL and Carting observations.
- Model-derived estimates: the frozen Phase 7 GraphSAGE model, with `route_type` toggled while other frozen prediction-time fields are held fixed.
- Graph fields are risk context only. They do not establish that network position causes route-type differences.
- No transportation cost, capacity, revenue, or SLA fields are available.

## Route-Type Counts

- FTL observations: 13,940.
- Carting observations: 12,429.
- Matched same-OD pairs: 23.

## Observed Matched-OD Evidence

- Equal-pair-weighted observed difference, FTL minus Carting: 3.0955 minutes.
- Bootstrap 95% CI: -5.7781 to 13.7972 minutes.
- Bootstrap 90% CI: -4.5778 to 11.9716 minutes.
- Positive values mean FTL was slower on average within the matched OD pair; negative values mean FTL was faster.
- The matched sample is small and highly unbalanced within many OD pairs, so this is descriptive evidence rather than a causal estimate.

## Decision Rules

1. Require both route types to be observed for the OD pair.
2. Require the model-predicted difference to exceed 5.0 minutes in absolute value.
3. Require the observed matched-OD direction and model direction to agree.
4. Label evidence strong only when at least 10 matched OD pairs support a non-zero 95% interval; moderate requires at least 5 pairs and a non-zero 90% interval.
5. Otherwise return `No confident recommendation`.

## Overall Framework Output

- Decision: `No confident recommendation`.
- Model-derived FTL minus Carting difference: 13.9380 minutes.
- Model-derived faster route: `Carting`.
- Evidence strength: `insufficient`.

The overall output is intentionally `No confident recommendation`: the available matched evidence is too limited to justify a route-type preference, even though the GraphSAGE counterfactual produces a time contrast.

## What Can Be Concluded

- FTL and Carting have different observed time distributions.
- Same-OD comparison is possible for 23 OD pairs.
- A model can produce a conditional time trade-off by toggling route type while holding the frozen feature context fixed.
- Graph position can be shown as a risk/context signal in the decision output.

## What Cannot Be Concluded

- The observed FTL-versus-Carting difference is not a causal route-type effect.
- The data do not support a universal FTL or Carting preference.
- Graph risk does not prove that a route type causes delay or that switching route type will remove it.
- Monetary optimization cannot be performed without route cost, fuel/toll, capacity, service-level, and shipment-value inputs.

## Required Inputs for Time-Cost Optimization

- Per-route transportation cost, fuel, toll, and carrier charges.
- Capacity and availability constraints.
- Shipment class, weight, volume, and service commitments.
- Route-type assignment feasibility and switching cost.
- Validated causal or experimental route-type performance estimates.

## Recommendation

Use `No confident recommendation` as the default for this dataset. Use FTL or Carting only for an OD pair where matched evidence is adequate, the GraphSAGE predicted time difference is operationally material, and both directions agree. Validate any route-type change with a matched or randomized operational pilot.
