# Phase 8 Network Bottleneck and Corridor Intelligence

## Scope and Definitions

- Structural metrics are computed from the validated Phase 5 training-history directed graph.
- Observed delay behavior uses canonical OD-leg observations and the challenge proxy `actual_time / osrm_time > 1.20`.
- Corridor chronicity requires at least 10 observed OD legs and a delayed-leg rate of at least 50%.
- Delay burden is defined as `max(actual_time - 1.20 * osrm_time, 0)` and is reported in minutes.
- Hub affected volume counts each incident canonical OD leg once, even when the hub is both endpoint fields in a row.
- Composite rankings combine percentile-ranked burden, volume, chronicity, and structural importance; they are not ratio-only rankings.

## Observed Dataset

- Canonical OD legs: 26,369.
- Facilities observed: 1,657.
- Directed corridors observed: 2,783.
- OD legs above the 1.20 proxy: 25,005 (94.83%).
- Total burden above proxy: 2,436,147.8 minutes.

## Top Five Hub Priorities

| Rank | Facility | Score | Structural | Affected legs | Delayed rate | Burden min | Burden share | In/Out degree |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `IND421302AAG` | 0.944 | 0.946 | 1,404 | 100.00% | 257,908.6 | 5.29% | 27/26 |
| 2 | `IND712311AAA` | 0.941 | 0.943 | 481 | 100.00% | 181,146.4 | 3.72% | 18/19 |
| 3 | `IND600056AAB` | 0.939 | 0.942 | 541 | 100.00% | 49,097.2 | 1.01% | 18/18 |
| 4 | `IND395023AAA` | 0.938 | 0.949 | 174 | 100.00% | 45,892.4 | 0.94% | 7/8 |
| 5 | `IND462022AAA` | 0.937 | 0.940 | 266 | 100.00% | 66,673.0 | 1.37% | 12/9 |

### Hub Diagnostics

1. `IND421302AAG`
   Structural importance: degree=53, betweenness=0.053639, clustering=0.054820.
   Delay behavior: median ratio=2.283, P90 ratio=4.683, affected delayed rate=100.00%.
   Volume/burden: 1,404 affected OD legs; 257,908.6 burden minutes (5.29% of ranked hub burden).
   Major incoming corridors: IND000000ACB->IND421302AAG (n=33, delayed=100.0%, burden=24650m); IND110037AAM->IND421302AAG (n=18, delayed=100.0%, burden=15100m); IND411033AAA->IND421302AAG (n=107, delayed=100.0%, burden=10504m).
   Major outgoing corridors: IND421302AAG->IND000000ACB (n=26, delayed=100.0%, burden=20675m); IND421302AAG->IND110037AAM (n=19, delayed=100.0%, burden=17255m); IND421302AAG->IND562132AAA (n=30, delayed=100.0%, burden=14802m).
   Diagnostic explanation: high network brokerage; balanced inbound/outbound connectivity; persistent proxy delay on incident legs; high operational exposure.
   Candidate intervention: Review hub throughput, handoff timing, and corridor-level operating windows.

2. `IND712311AAA`
   Structural importance: degree=37, betweenness=0.086902, clustering=0.031298.
   Delay behavior: median ratio=2.611, P90 ratio=6.862, affected delayed rate=100.00%.
   Volume/burden: 481 affected OD legs; 181,146.4 burden minutes (3.72% of ranked hub burden).
   Major incoming corridors: IND000000ACB->IND712311AAA (n=48, delayed=100.0%, burden=45888m); IND421302AAG->IND712311AAA (n=9, delayed=100.0%, burden=11432m); IND751002AAB->IND712311AAA (n=25, delayed=100.0%, burden=8644m).
   Major outgoing corridors: IND712311AAA->IND781018AAB (n=8, delayed=100.0%, burden=12141m); IND712311AAA->IND000000ACB (n=11, delayed=100.0%, burden=9242m); IND712311AAA->IND751002AAB (n=27, delayed=100.0%, burden=8462m).
   Diagnostic explanation: high network brokerage; balanced inbound/outbound connectivity; persistent proxy delay on incident legs.
   Candidate intervention: Review hub throughput, handoff timing, and corridor-level operating windows.

3. `IND600056AAB`
   Structural importance: degree=36, betweenness=0.041456, clustering=0.038088.
   Delay behavior: median ratio=1.923, P90 ratio=3.030, affected delayed rate=100.00%.
   Volume/burden: 541 affected OD legs; 49,097.2 burden minutes (1.01% of ranked hub burden).
   Major incoming corridors: IND000000ACB->IND600056AAB (n=14, delayed=100.0%, burden=16593m); IND562132AAA->IND600056AAB (n=14, delayed=100.0%, burden=2491m); IND600032AAB->IND600056AAB (n=64, delayed=100.0%, burden=2228m).
   Major outgoing corridors: IND600056AAB->IND562132AAA (n=16, delayed=100.0%, burden=2605m); IND600056AAB->IND600008AAC (n=32, delayed=100.0%, burden=2240m); IND600056AAB->IND501359AAE (n=7, delayed=100.0%, burden=1978m).
   Diagnostic explanation: high network brokerage; balanced inbound/outbound connectivity; persistent proxy delay on incident legs; high operational exposure.
   Candidate intervention: Review hub throughput, handoff timing, and corridor-level operating windows.

4. `IND395023AAA`
   Structural importance: degree=15, betweenness=0.010914, clustering=0.175000.
   Delay behavior: median ratio=1.882, P90 ratio=2.545, affected delayed rate=100.00%.
   Volume/burden: 174 affected OD legs; 45,892.4 burden minutes (0.94% of ranked hub burden).
   Major incoming corridors: IND416012AAA->IND395023AAA (n=15, delayed=100.0%, burden=4049m); IND382430AAB->IND395023AAA (n=30, delayed=100.0%, burden=3882m); IND421302AAG->IND395023AAA (n=11, delayed=100.0%, burden=2596m).
   Major outgoing corridors: IND395023AAA->IND562132AAA (n=20, delayed=100.0%, burden=12786m); IND395023AAA->IND110037AAM (n=18, delayed=100.0%, burden=10062m); IND395023AAA->IND411033AAA (n=11, delayed=100.0%, burden=5178m).
   Diagnostic explanation: high network brokerage; balanced inbound/outbound connectivity; persistent proxy delay on incident legs.
   Candidate intervention: Review hub throughput, handoff timing, and corridor-level operating windows.

5. `IND462022AAA`
   Structural importance: degree=21, betweenness=0.023363, clustering=0.053398.
   Delay behavior: median ratio=2.217, P90 ratio=4.417, affected delayed rate=100.00%.
   Volume/burden: 266 affected OD legs; 66,673.0 burden minutes (1.37% of ranked hub burden).
   Major incoming corridors: IND501359AAE->IND462022AAA (n=20, delayed=100.0%, burden=11004m); IND562132AAA->IND462022AAA (n=13, delayed=100.0%, burden=10498m); IND000000ACB->IND462022AAA (n=18, delayed=100.0%, burden=6797m).
   Major outgoing corridors: IND462022AAA->IND000000ACB (n=26, delayed=100.0%, burden=11745m); IND462022AAA->IND209304AAA (n=25, delayed=100.0%, burden=9155m); IND462022AAA->IND842003AAB (n=8, delayed=100.0%, burden=2324m).
   Diagnostic explanation: high network brokerage; balanced inbound/outbound connectivity; persistent proxy delay on incident legs.
   Candidate intervention: Review hub throughput, handoff timing, and corridor-level operating windows.

## Chronic Corridor Priorities

| Rank | Corridor | OD legs | Delayed rate | Median ratio | Burden min | Burden share | Priority score |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | `IND000000ACB -> IND160002AAC` | 58 | 100.00% | 2.205 | 15,957.6 | 0.83% | 0.875 |
| 2 | `IND400072AAD -> IND421302AAG` | 99 | 100.00% | 2.727 | 5,526.8 | 0.29% | 0.870 |
| 3 | `IND847226AAA -> IND842001AAA` | 21 | 100.00% | 8.976 | 13,516.2 | 0.70% | 0.866 |
| 4 | `IND000000ACB -> IND712311AAA` | 48 | 100.00% | 2.032 | 45,887.6 | 2.39% | 0.865 |
| 5 | `IND400072AAB -> IND421302AAG` | 63 | 100.00% | 2.958 | 4,069.0 | 0.21% | 0.863 |
| 6 | `IND421302AAG -> IND401104AAA` | 78 | 100.00% | 2.756 | 3,977.0 | 0.21% | 0.861 |
| 7 | `IND160002AAC -> IND000000ACB` | 66 | 100.00% | 1.991 | 13,063.8 | 0.68% | 0.859 |
| 8 | `IND421302AAG -> IND411033AAA` | 72 | 100.00% | 2.196 | 7,707.4 | 0.40% | 0.858 |
| 9 | `IND000000ACB -> IND562132AAA` | 66 | 100.00% | 1.899 | 71,657.0 | 3.74% | 0.858 |
| 10 | `IND000000ACB -> IND131028AAB` | 92 | 100.00% | 2.074 | 9,156.0 | 0.48% | 0.857 |
| 11 | `IND411033AAA -> IND421302AAG` | 107 | 100.00% | 1.990 | 10,504.4 | 0.55% | 0.857 |
| 12 | `IND000000ACB -> IND201301AAM` | 39 | 100.00% | 2.620 | 4,897.8 | 0.26% | 0.855 |
| 13 | `IND421302AAG -> IND400102AAC` | 62 | 100.00% | 2.669 | 3,895.6 | 0.20% | 0.855 |
| 14 | `IND421302AAG -> IND400072AAB` | 105 | 100.00% | 2.545 | 3,623.4 | 0.19% | 0.853 |
| 15 | `IND500010AAB -> IND501359AAE` | 39 | 100.00% | 3.378 | 3,493.2 | 0.18% | 0.852 |

## Top Combined Corridor Priorities

| Rank | Corridor | OD legs | Delayed rate | Median ratio | Burden min | Priority score |
|---:|---|---:|---:|---:|---:|---:|
| 1 | `IND000000ACB -> IND160002AAC` | 58 | 100.00% | 2.205 | 15,957.6 | 0.875 |
| 2 | `IND400072AAD -> IND421302AAG` | 99 | 100.00% | 2.727 | 5,526.8 | 0.870 |
| 3 | `IND847226AAA -> IND842001AAA` | 21 | 100.00% | 8.976 | 13,516.2 | 0.866 |
| 4 | `IND000000ACB -> IND712311AAA` | 48 | 100.00% | 2.032 | 45,887.6 | 0.865 |
| 5 | `IND400072AAB -> IND421302AAG` | 63 | 100.00% | 2.958 | 4,069.0 | 0.863 |
| 6 | `IND421302AAG -> IND401104AAA` | 78 | 100.00% | 2.756 | 3,977.0 | 0.861 |
| 7 | `IND160002AAC -> IND000000ACB` | 66 | 100.00% | 1.991 | 13,063.8 | 0.859 |
| 8 | `IND421302AAG -> IND411033AAA` | 72 | 100.00% | 2.196 | 7,707.4 | 0.858 |
| 9 | `IND000000ACB -> IND562132AAA` | 66 | 100.00% | 1.899 | 71,657.0 | 0.858 |
| 10 | `IND000000ACB -> IND131028AAB` | 92 | 100.00% | 2.074 | 9,156.0 | 0.857 |
| 11 | `IND411033AAA -> IND421302AAG` | 107 | 100.00% | 1.990 | 10,504.4 | 0.857 |
| 12 | `IND000000ACB -> IND201301AAM` | 39 | 100.00% | 2.620 | 4,897.8 | 0.855 |
| 13 | `IND421302AAG -> IND400102AAC` | 62 | 100.00% | 2.669 | 3,895.6 | 0.855 |
| 14 | `IND421302AAG -> IND400072AAB` | 105 | 100.00% | 2.545 | 3,623.4 | 0.853 |
| 15 | `IND500010AAB -> IND501359AAE` | 39 | 100.00% | 3.378 | 3,493.2 | 0.852 |

## Scenario Analysis

Scenario rows are assumptions, not observed outcomes. Burden-abatement columns reduce above-proxy burden proportionally. Gap-scenario columns reduce the observed positive actual-minus-OSRM gap and then recompute proxy status.

| Entity | Target | Reduction | Baseline legs | Baseline burden min | Burden reduced min | Proxy-delayed legs avoided | Proxy-delayed rate after gap scenario |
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

## Intervention Categories

| Entity | Target | Category | Evidence | Recommendation | Support | Required validation data |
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

## Evidence Boundaries

- Observed statistics: OD-leg volumes, ratios, delayed rates, burden minutes, degrees, betweenness, and clustering.
- Model-derived estimates: none used in the rankings; Phase 4-7 predictive models are not treated as operational measurements here.
- Assumptions: the 1.20 ratio is a challenge-defined diagnostic proxy, not an SLA; 50% delayed rate and 10-leg minimum are analytical thresholds; burden minutes are an exposure proxy, not revenue-at-risk.
- These results do not establish contractual SLA breaches, root cause, staffing requirements, or revenue impact.
- Revenue-at-risk cannot be defensibly calculated from this dataset. Once shipment-value, margin, penalty, cancellation, and intervention-cost fields are available, estimate impact as affected shipment volume × attributable financial loss per shipment, with uncertainty bounds and a controlled pre/post evaluation.

## Intervention Recommendation

Proceed first with the top 5 hubs and the chronic corridors listed above, prioritizing entities with both high burden and high affected volume. Begin intervention analysis with receiving/dispatch timestamps, scan dwell, capacity, handoff queues, and corridor operating windows; those causal fields are not present in the current dataset.

The rankings identify where to investigate, not which intervention will work. Operational validation is required before action.
