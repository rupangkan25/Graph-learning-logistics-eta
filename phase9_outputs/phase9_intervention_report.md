# Phase 9 Intervention and Impact Analysis

## Scope

- Priority hubs: `IND421302AAG`, `IND712311AAA`, `IND600056AAB`, `IND395023AAA`, and `IND462022AAA`.
- Priority corridors: the top combined corridor priorities from Phase 8.
- Observed data: validated canonical OD-leg observations and the Phase 5 training-history graph.
- No ML predictions, SLA fields, capacity fields, cost fields, or revenue fields are used.

## Observed Exposure

- Canonical OD legs: 26,369.
- Proxy-delayed OD legs: 25,005 (94.83%).
- Total above-proxy burden: 2,436,147.8 minutes.

| Hub | Affected OD legs | Burden min | Median ratio | P90 ratio | Betweenness | In/Out degree |
|---|---:|---:|---:|---:|---:|---:|
| `IND421302AAG` | 1,404 | 257,908.6 | 2.283 | 4.683 | 0.053639 | 27/26 |
| `IND712311AAA` | 481 | 181,146.4 | 2.611 | 6.862 | 0.086902 | 18/19 |
| `IND600056AAB` | 541 | 49,097.2 | 1.923 | 3.030 | 0.041456 | 18/18 |
| `IND395023AAA` | 174 | 45,892.4 | 1.882 | 2.545 | 0.010914 | 7/8 |
| `IND462022AAA` | 266 | 66,673.0 | 2.217 | 4.417 | 0.023363 | 12/9 |

| Corridor | OD legs | Burden min | Median ratio | P90 ratio | Delayed rate |
|---|---:|---:|---:|---:|---:|
| `IND000000ACB -> IND160002AAC` | 58 | 15,957.6 | 2.205 | 3.842 | 100.00% |
| `IND400072AAD -> IND421302AAG` | 99 | 5,526.8 | 2.727 | 7.599 | 100.00% |
| `IND847226AAA -> IND842001AAA` | 21 | 13,516.2 | 8.976 | 9.417 | 100.00% |
| `IND000000ACB -> IND712311AAA` | 48 | 45,887.6 | 2.032 | 2.370 | 100.00% |
| `IND400072AAB -> IND421302AAG` | 63 | 4,069.0 | 2.958 | 7.997 | 100.00% |
| `IND421302AAG -> IND401104AAA` | 78 | 3,977.0 | 2.756 | 4.620 | 100.00% |
| `IND160002AAC -> IND000000ACB` | 66 | 13,063.8 | 1.991 | 2.659 | 100.00% |
| `IND421302AAG -> IND411033AAA` | 72 | 7,707.4 | 2.196 | 2.835 | 100.00% |
| `IND000000ACB -> IND562132AAA` | 66 | 71,657.0 | 1.899 | 2.063 | 100.00% |
| `IND000000ACB -> IND131028AAB` | 92 | 9,156.0 | 2.074 | 2.997 | 100.00% |

## Scenario Method

All scenario results are assumptions, not observed outcomes. The burden scenario removes 10%, 20%, or 30% of the measured above-proxy burden. The gap scenario reduces each leg's positive actual-minus-OSRM gap by the same percentage and recomputes the proxy flag.

## Scenario Results

| Entity | Target | Reduction | Baseline legs | Baseline burden min | Burden reduced min | Proxy-delayed legs avoided | Proxy rate after gap scenario |
|---|---|---:|---:|---:|---:|---:|---:|
| hub | `IND421302AAG` | 10% | 1,404 | 257,908.6 | 25,790.9 | 0 | 100.00% |
| hub | `IND421302AAG` | 20% | 1,404 | 257,908.6 | 51,581.7 | 1 | 99.93% |
| hub | `IND421302AAG` | 30% | 1,404 | 257,908.6 | 77,372.6 | 1 | 99.93% |
| hub | `IND712311AAA` | 10% | 481 | 181,146.4 | 18,114.6 | 0 | 100.00% |
| hub | `IND712311AAA` | 20% | 481 | 181,146.4 | 36,229.3 | 0 | 100.00% |
| hub | `IND712311AAA` | 30% | 481 | 181,146.4 | 54,343.9 | 0 | 100.00% |
| hub | `IND600056AAB` | 10% | 541 | 49,097.2 | 4,909.7 | 1 | 99.82% |
| hub | `IND600056AAB` | 20% | 541 | 49,097.2 | 9,819.4 | 1 | 99.82% |
| hub | `IND600056AAB` | 30% | 541 | 49,097.2 | 14,729.2 | 4 | 99.26% |
| hub | `IND395023AAA` | 10% | 174 | 45,892.4 | 4,589.2 | 0 | 100.00% |
| hub | `IND395023AAA` | 20% | 174 | 45,892.4 | 9,178.5 | 0 | 100.00% |
| hub | `IND395023AAA` | 30% | 174 | 45,892.4 | 13,767.7 | 0 | 100.00% |
| hub | `IND462022AAA` | 10% | 266 | 66,673.0 | 6,667.3 | 0 | 100.00% |
| hub | `IND462022AAA` | 20% | 266 | 66,673.0 | 13,334.6 | 0 | 100.00% |
| hub | `IND462022AAA` | 30% | 266 | 66,673.0 | 20,001.9 | 1 | 99.62% |
| corridor | `IND000000ACB -> IND160002AAC` | 10% | 58 | 15,957.6 | 1,595.8 | 0 | 100.00% |
| corridor | `IND000000ACB -> IND160002AAC` | 20% | 58 | 15,957.6 | 3,191.5 | 0 | 100.00% |
| corridor | `IND000000ACB -> IND160002AAC` | 30% | 58 | 15,957.6 | 4,787.3 | 0 | 100.00% |
| corridor | `IND400072AAD -> IND421302AAG` | 10% | 99 | 5,526.8 | 552.7 | 0 | 100.00% |
| corridor | `IND400072AAD -> IND421302AAG` | 20% | 99 | 5,526.8 | 1,105.4 | 0 | 100.00% |
| corridor | `IND400072AAD -> IND421302AAG` | 30% | 99 | 5,526.8 | 1,658.0 | 0 | 100.00% |
| corridor | `IND847226AAA -> IND842001AAA` | 10% | 21 | 13,516.2 | 1,351.6 | 0 | 100.00% |
| corridor | `IND847226AAA -> IND842001AAA` | 20% | 21 | 13,516.2 | 2,703.2 | 0 | 100.00% |
| corridor | `IND847226AAA -> IND842001AAA` | 30% | 21 | 13,516.2 | 4,054.9 | 0 | 100.00% |
| corridor | `IND000000ACB -> IND712311AAA` | 10% | 48 | 45,887.6 | 4,588.8 | 0 | 100.00% |
| corridor | `IND000000ACB -> IND712311AAA` | 20% | 48 | 45,887.6 | 9,177.5 | 0 | 100.00% |
| corridor | `IND000000ACB -> IND712311AAA` | 30% | 48 | 45,887.6 | 13,766.3 | 0 | 100.00% |
| corridor | `IND400072AAB -> IND421302AAG` | 10% | 63 | 4,069.0 | 406.9 | 0 | 100.00% |
| corridor | `IND400072AAB -> IND421302AAG` | 20% | 63 | 4,069.0 | 813.8 | 0 | 100.00% |
| corridor | `IND400072AAB -> IND421302AAG` | 30% | 63 | 4,069.0 | 1,220.7 | 0 | 100.00% |
| corridor | `IND421302AAG -> IND401104AAA` | 10% | 78 | 3,977.0 | 397.7 | 0 | 100.00% |
| corridor | `IND421302AAG -> IND401104AAA` | 20% | 78 | 3,977.0 | 795.4 | 0 | 100.00% |
| corridor | `IND421302AAG -> IND401104AAA` | 30% | 78 | 3,977.0 | 1,193.1 | 0 | 100.00% |
| corridor | `IND160002AAC -> IND000000ACB` | 10% | 66 | 13,063.8 | 1,306.4 | 0 | 100.00% |
| corridor | `IND160002AAC -> IND000000ACB` | 20% | 66 | 13,063.8 | 2,612.8 | 0 | 100.00% |
| corridor | `IND160002AAC -> IND000000ACB` | 30% | 66 | 13,063.8 | 3,919.1 | 0 | 100.00% |
| corridor | `IND421302AAG -> IND411033AAA` | 10% | 72 | 7,707.4 | 770.7 | 0 | 100.00% |
| corridor | `IND421302AAG -> IND411033AAA` | 20% | 72 | 7,707.4 | 1,541.5 | 0 | 100.00% |
| corridor | `IND421302AAG -> IND411033AAA` | 30% | 72 | 7,707.4 | 2,312.2 | 0 | 100.00% |
| corridor | `IND000000ACB -> IND562132AAA` | 10% | 66 | 71,657.0 | 7,165.7 | 0 | 100.00% |
| corridor | `IND000000ACB -> IND562132AAA` | 20% | 66 | 71,657.0 | 14,331.4 | 0 | 100.00% |
| corridor | `IND000000ACB -> IND562132AAA` | 30% | 66 | 71,657.0 | 21,497.1 | 0 | 100.00% |
| corridor | `IND000000ACB -> IND131028AAB` | 10% | 92 | 9,156.0 | 915.6 | 0 | 100.00% |
| corridor | `IND000000ACB -> IND131028AAB` | 20% | 92 | 9,156.0 | 1,831.2 | 0 | 100.00% |
| corridor | `IND000000ACB -> IND131028AAB` | 30% | 92 | 9,156.0 | 2,746.8 | 0 | 100.00% |

## Intervention Categories and Required Validation

| Entity | Target | Category | Evidence | Recommendation | Support | Required data |
|---|---|---|---|---|---|---|
| hub | `IND421302AAG` | facility_process | Observed high incident volume and burden with training-graph structural importance | Review hub throughput, handoff timing, and corridor-level operating windows | prioritize for investigation | facility scan timestamps, receiving/dispatch timestamps, queue dwell, sort events, staffing/capacity proxies |
| hub | `IND421302AAG` | parallel_corridor | Observed multiple incoming/outgoing corridors | Evaluate rerouting or parallel-corridor allocation using service feasibility and operating-window data | hypothesis only | available alternative corridors, lane capacity, cost, service constraints, handoff timestamps |
| hub | `IND421302AAG` | scheduling_cutoff | Observed delay concentration by corridor; causality not identified | Test cutoff and departure-wave changes against before/after delay outcomes | hypothesis only | cutoff adherence, scheduled/actual departure, arrival-window and missed-wave records |
| hub | `IND421302AAG` | route_type_shift | Route type is observed, but same-OD overlap is limited across the project | Do not make a route-type shift decision from this dataset; use route type only for a controlled operational test | not supported as causal claim | same-OD route-type assignment, comparable shipment mix, cost, capacity, and randomized/controlled outcome data |
| hub | `IND712311AAA` | facility_process | Observed high incident volume and burden with training-graph structural importance | Review hub throughput, handoff timing, and corridor-level operating windows | prioritize for investigation | facility scan timestamps, receiving/dispatch timestamps, queue dwell, sort events, staffing/capacity proxies |
| hub | `IND712311AAA` | parallel_corridor | Observed multiple incoming/outgoing corridors | Evaluate rerouting or parallel-corridor allocation using service feasibility and operating-window data | hypothesis only | available alternative corridors, lane capacity, cost, service constraints, handoff timestamps |
| hub | `IND712311AAA` | scheduling_cutoff | Observed delay concentration by corridor; causality not identified | Test cutoff and departure-wave changes against before/after delay outcomes | hypothesis only | cutoff adherence, scheduled/actual departure, arrival-window and missed-wave records |
| hub | `IND712311AAA` | route_type_shift | Route type is observed, but same-OD overlap is limited across the project | Do not make a route-type shift decision from this dataset; use route type only for a controlled operational test | not supported as causal claim | same-OD route-type assignment, comparable shipment mix, cost, capacity, and randomized/controlled outcome data |
| hub | `IND600056AAB` | facility_process | Observed high incident volume and burden with training-graph structural importance | Review hub throughput, handoff timing, and corridor-level operating windows | prioritize for investigation | facility scan timestamps, receiving/dispatch timestamps, queue dwell, sort events, staffing/capacity proxies |
| hub | `IND600056AAB` | parallel_corridor | Observed multiple incoming/outgoing corridors | Evaluate rerouting or parallel-corridor allocation using service feasibility and operating-window data | hypothesis only | available alternative corridors, lane capacity, cost, service constraints, handoff timestamps |
| hub | `IND600056AAB` | scheduling_cutoff | Observed delay concentration by corridor; causality not identified | Test cutoff and departure-wave changes against before/after delay outcomes | hypothesis only | cutoff adherence, scheduled/actual departure, arrival-window and missed-wave records |
| hub | `IND600056AAB` | route_type_shift | Route type is observed, but same-OD overlap is limited across the project | Do not make a route-type shift decision from this dataset; use route type only for a controlled operational test | not supported as causal claim | same-OD route-type assignment, comparable shipment mix, cost, capacity, and randomized/controlled outcome data |
| hub | `IND395023AAA` | facility_process | Observed high incident volume and burden with training-graph structural importance | Review hub throughput, handoff timing, and corridor-level operating windows | prioritize for investigation | facility scan timestamps, receiving/dispatch timestamps, queue dwell, sort events, staffing/capacity proxies |
| hub | `IND395023AAA` | parallel_corridor | Observed multiple incoming/outgoing corridors | Evaluate rerouting or parallel-corridor allocation using service feasibility and operating-window data | hypothesis only | available alternative corridors, lane capacity, cost, service constraints, handoff timestamps |
| hub | `IND395023AAA` | scheduling_cutoff | Observed delay concentration by corridor; causality not identified | Test cutoff and departure-wave changes against before/after delay outcomes | hypothesis only | cutoff adherence, scheduled/actual departure, arrival-window and missed-wave records |
| hub | `IND395023AAA` | route_type_shift | Route type is observed, but same-OD overlap is limited across the project | Do not make a route-type shift decision from this dataset; use route type only for a controlled operational test | not supported as causal claim | same-OD route-type assignment, comparable shipment mix, cost, capacity, and randomized/controlled outcome data |
| hub | `IND462022AAA` | facility_process | Observed high incident volume and burden with training-graph structural importance | Review hub throughput, handoff timing, and corridor-level operating windows | prioritize for investigation | facility scan timestamps, receiving/dispatch timestamps, queue dwell, sort events, staffing/capacity proxies |
| hub | `IND462022AAA` | parallel_corridor | Observed multiple incoming/outgoing corridors | Evaluate rerouting or parallel-corridor allocation using service feasibility and operating-window data | hypothesis only | available alternative corridors, lane capacity, cost, service constraints, handoff timestamps |
| hub | `IND462022AAA` | scheduling_cutoff | Observed delay concentration by corridor; causality not identified | Test cutoff and departure-wave changes against before/after delay outcomes | hypothesis only | cutoff adherence, scheduled/actual departure, arrival-window and missed-wave records |
| hub | `IND462022AAA` | route_type_shift | Route type is observed, but same-OD overlap is limited across the project | Do not make a route-type shift decision from this dataset; use route type only for a controlled operational test | not supported as causal claim | same-OD route-type assignment, comparable shipment mix, cost, capacity, and randomized/controlled outcome data |
| corridor | `IND000000ACB -> IND160002AAC` | scheduling_cutoff | Observed 58 OD legs, 100.0% proxy-delayed, and 15957.6 burden minutes | Test departure-wave, cutoff adherence, and operating-window changes on this corridor | prioritize for investigation | scheduled/actual departure, cutoff adherence, transit handoffs, missed connection and delay reason fields |
| corridor | `IND000000ACB -> IND160002AAC` | parallel_corridor | Priority is based on observed corridor burden and volume | Evaluate feasible parallel routing or alternate handoff sequence | hypothesis only | alternate lane availability, capacity, cost, service constraints, and comparable route outcomes |
| corridor | `IND000000ACB -> IND160002AAC` | route_type_shift | single route type observed; route-type causality is not established | Consider only as a controlled experiment after same-OD comparability is established | not supported as causal claim | same-OD route-type overlap, matched shipment characteristics, cost, capacity, and controlled outcomes |
| corridor | `IND400072AAD -> IND421302AAG` | scheduling_cutoff | Observed 99 OD legs, 100.0% proxy-delayed, and 5526.8 burden minutes | Test departure-wave, cutoff adherence, and operating-window changes on this corridor | prioritize for investigation | scheduled/actual departure, cutoff adherence, transit handoffs, missed connection and delay reason fields |
| corridor | `IND400072AAD -> IND421302AAG` | parallel_corridor | Priority is based on observed corridor burden and volume | Evaluate feasible parallel routing or alternate handoff sequence | hypothesis only | alternate lane availability, capacity, cost, service constraints, and comparable route outcomes |
| corridor | `IND400072AAD -> IND421302AAG` | route_type_shift | single route type observed; route-type causality is not established | Consider only as a controlled experiment after same-OD comparability is established | not supported as causal claim | same-OD route-type overlap, matched shipment characteristics, cost, capacity, and controlled outcomes |
| corridor | `IND847226AAA -> IND842001AAA` | scheduling_cutoff | Observed 21 OD legs, 100.0% proxy-delayed, and 13516.2 burden minutes | Test departure-wave, cutoff adherence, and operating-window changes on this corridor | prioritize for investigation | scheduled/actual departure, cutoff adherence, transit handoffs, missed connection and delay reason fields |
| corridor | `IND847226AAA -> IND842001AAA` | parallel_corridor | Priority is based on observed corridor burden and volume | Evaluate feasible parallel routing or alternate handoff sequence | hypothesis only | alternate lane availability, capacity, cost, service constraints, and comparable route outcomes |
| corridor | `IND847226AAA -> IND842001AAA` | route_type_shift | single route type observed; route-type causality is not established | Consider only as a controlled experiment after same-OD comparability is established | not supported as causal claim | same-OD route-type overlap, matched shipment characteristics, cost, capacity, and controlled outcomes |
| corridor | `IND000000ACB -> IND712311AAA` | scheduling_cutoff | Observed 48 OD legs, 100.0% proxy-delayed, and 45887.6 burden minutes | Test departure-wave, cutoff adherence, and operating-window changes on this corridor | prioritize for investigation | scheduled/actual departure, cutoff adherence, transit handoffs, missed connection and delay reason fields |
| corridor | `IND000000ACB -> IND712311AAA` | parallel_corridor | Priority is based on observed corridor burden and volume | Evaluate feasible parallel routing or alternate handoff sequence | hypothesis only | alternate lane availability, capacity, cost, service constraints, and comparable route outcomes |
| corridor | `IND000000ACB -> IND712311AAA` | route_type_shift | single route type observed; route-type causality is not established | Consider only as a controlled experiment after same-OD comparability is established | not supported as causal claim | same-OD route-type overlap, matched shipment characteristics, cost, capacity, and controlled outcomes |
| corridor | `IND400072AAB -> IND421302AAG` | scheduling_cutoff | Observed 63 OD legs, 100.0% proxy-delayed, and 4069.0 burden minutes | Test departure-wave, cutoff adherence, and operating-window changes on this corridor | prioritize for investigation | scheduled/actual departure, cutoff adherence, transit handoffs, missed connection and delay reason fields |
| corridor | `IND400072AAB -> IND421302AAG` | parallel_corridor | Priority is based on observed corridor burden and volume | Evaluate feasible parallel routing or alternate handoff sequence | hypothesis only | alternate lane availability, capacity, cost, service constraints, and comparable route outcomes |
| corridor | `IND400072AAB -> IND421302AAG` | route_type_shift | single route type observed; route-type causality is not established | Consider only as a controlled experiment after same-OD comparability is established | not supported as causal claim | same-OD route-type overlap, matched shipment characteristics, cost, capacity, and controlled outcomes |
| corridor | `IND421302AAG -> IND401104AAA` | scheduling_cutoff | Observed 78 OD legs, 100.0% proxy-delayed, and 3977.0 burden minutes | Test departure-wave, cutoff adherence, and operating-window changes on this corridor | prioritize for investigation | scheduled/actual departure, cutoff adherence, transit handoffs, missed connection and delay reason fields |
| corridor | `IND421302AAG -> IND401104AAA` | parallel_corridor | Priority is based on observed corridor burden and volume | Evaluate feasible parallel routing or alternate handoff sequence | hypothesis only | alternate lane availability, capacity, cost, service constraints, and comparable route outcomes |
| corridor | `IND421302AAG -> IND401104AAA` | route_type_shift | single route type observed; route-type causality is not established | Consider only as a controlled experiment after same-OD comparability is established | not supported as causal claim | same-OD route-type overlap, matched shipment characteristics, cost, capacity, and controlled outcomes |
| corridor | `IND160002AAC -> IND000000ACB` | scheduling_cutoff | Observed 66 OD legs, 100.0% proxy-delayed, and 13063.8 burden minutes | Test departure-wave, cutoff adherence, and operating-window changes on this corridor | prioritize for investigation | scheduled/actual departure, cutoff adherence, transit handoffs, missed connection and delay reason fields |
| corridor | `IND160002AAC -> IND000000ACB` | parallel_corridor | Priority is based on observed corridor burden and volume | Evaluate feasible parallel routing or alternate handoff sequence | hypothesis only | alternate lane availability, capacity, cost, service constraints, and comparable route outcomes |
| corridor | `IND160002AAC -> IND000000ACB` | route_type_shift | single route type observed; route-type causality is not established | Consider only as a controlled experiment after same-OD comparability is established | not supported as causal claim | same-OD route-type overlap, matched shipment characteristics, cost, capacity, and controlled outcomes |
| corridor | `IND421302AAG -> IND411033AAA` | scheduling_cutoff | Observed 72 OD legs, 100.0% proxy-delayed, and 7707.4 burden minutes | Test departure-wave, cutoff adherence, and operating-window changes on this corridor | prioritize for investigation | scheduled/actual departure, cutoff adherence, transit handoffs, missed connection and delay reason fields |
| corridor | `IND421302AAG -> IND411033AAA` | parallel_corridor | Priority is based on observed corridor burden and volume | Evaluate feasible parallel routing or alternate handoff sequence | hypothesis only | alternate lane availability, capacity, cost, service constraints, and comparable route outcomes |
| corridor | `IND421302AAG -> IND411033AAA` | route_type_shift | single route type observed; route-type causality is not established | Consider only as a controlled experiment after same-OD comparability is established | not supported as causal claim | same-OD route-type overlap, matched shipment characteristics, cost, capacity, and controlled outcomes |
| corridor | `IND000000ACB -> IND562132AAA` | scheduling_cutoff | Observed 66 OD legs, 100.0% proxy-delayed, and 71657.0 burden minutes | Test departure-wave, cutoff adherence, and operating-window changes on this corridor | prioritize for investigation | scheduled/actual departure, cutoff adherence, transit handoffs, missed connection and delay reason fields |
| corridor | `IND000000ACB -> IND562132AAA` | parallel_corridor | Priority is based on observed corridor burden and volume | Evaluate feasible parallel routing or alternate handoff sequence | hypothesis only | alternate lane availability, capacity, cost, service constraints, and comparable route outcomes |
| corridor | `IND000000ACB -> IND562132AAA` | route_type_shift | single route type observed; route-type causality is not established | Consider only as a controlled experiment after same-OD comparability is established | not supported as causal claim | same-OD route-type overlap, matched shipment characteristics, cost, capacity, and controlled outcomes |
| corridor | `IND000000ACB -> IND131028AAB` | scheduling_cutoff | Observed 92 OD legs, 100.0% proxy-delayed, and 9156.0 burden minutes | Test departure-wave, cutoff adherence, and operating-window changes on this corridor | prioritize for investigation | scheduled/actual departure, cutoff adherence, transit handoffs, missed connection and delay reason fields |
| corridor | `IND000000ACB -> IND131028AAB` | parallel_corridor | Priority is based on observed corridor burden and volume | Evaluate feasible parallel routing or alternate handoff sequence | hypothesis only | alternate lane availability, capacity, cost, service constraints, and comparable route outcomes |
| corridor | `IND000000ACB -> IND131028AAB` | route_type_shift | single route type observed; route-type causality is not established | Consider only as a controlled experiment after same-OD comparability is established | not supported as causal claim | same-OD route-type overlap, matched shipment characteristics, cost, capacity, and controlled outcomes |

## Uncertainty and Assumptions

| Item | Limitation | Impact | Required validation data |
|---|---|---|---|
| Delay proxy | actual_time / osrm_time > 1.20 is a challenge-defined diagnostic proxy | Does not establish contractual lateness or customer harm | SLA definitions, promised timestamps, actual delivery commitments |
| Burden construction | Burden uses max(actual_time - 1.20*osrm_time, 0) | Exposure proxy; not a causal decomposition of delay | stage-level dwell and delay-reason fields |
| Scenario reduction | 10/20/30% reduction is proportional and immediately realized | Counterfactual only; no implementation cost, capacity, or substitution effects modeled | pilot results, capacity constraints, rerouting effects, operating cost |
| Hub attribution | An incident OD leg is attributed to both endpoints when ranking hubs | Hub burdens overlap and must not be summed as independent network totals | event-level facility dwell and handoff attribution |
| Route-type intervention | Limited same-OD FTL/Carting overlap prevents causal comparison | Route-type shift is hypothesis-only | matched same-OD experiments or robust observational controls |
| Financial impact | Shipment value, penalty, retention, and cost fields are absent | Revenue-at-risk and ROI cannot be calculated | shipment value, margin, SLA penalty, cancellation, and intervention cost data |

## Top Three Recommendations for Network Operations

The ranking below is by estimated 30% burden reduction opportunity. These opportunities overlap when a hub and one of its corridors are both listed; their burden reductions must not be added without a deduplication analysis.

| Rank | Entity | Intervention | Baseline burden min | 30% scenario reduction min | Priority basis |
|---:|---|---|---:|---:|---|
| 1 | `hub: IND421302AAG` | facility/process improvement | 257,908.6 | 77,372.6 | highest affected-volume and structural/burden combination |
| 2 | `hub: IND712311AAA` | facility/process improvement | 181,146.4 | 54,343.9 | highest affected-volume and structural/burden combination |
| 3 | `corridor: IND000000ACB -> IND562132AAA` | scheduling/cutoff and corridor operating-window test | 71,657.0 | 21,497.1 | highest combined corridor burden and exposure ranking |

## Financial Impact Boundary

Revenue-at-risk cannot be defensibly calculated from this dataset. A later business-impact analysis requires shipment value, margin, SLA penalty, cancellation/retention outcomes, and intervention cost. With those fields, estimate attributable financial impact using affected shipment volume, validated causal delay reduction, loss/penalty per shipment, and uncertainty bounds from a controlled pilot.

## Recommendation

Proceed to operational intervention analysis for the top three recommendations, beginning with a data-collection and pilot-design stage. Do not interpret the scenarios as guaranteed savings, capacity release, or SLA improvement.
