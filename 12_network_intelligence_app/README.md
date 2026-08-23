# Graph Learning for Network-Aware ETA Prediction

Phase 12 is an interactive research prototype for investigating how a logistics network can behave differently from a conventional routing estimate.

The primary workflow is:

1. Select a source facility, destination facility, and route type.
2. Inspect the selected journey in an abstract directed network view.
3. Compare the historical OSRM estimate with the network-aware GraphSAGE prediction.
4. Review corridor, hub, and structural evidence.
5. Continue into network, bottleneck, intervention, and route-decision analysis.

This is a research prototype based on historical logistics data. It is not connected to live operational systems, live routing, or a production ETA service.

## Run locally

From this directory:

```powershell
npm.cmd install
npm.cmd run dev
```

Open `http://127.0.0.1:5173`.

To build the production bundle:

```powershell
npm.cmd run build
```

## Application structure

- `Explore ETA`: primary journey investigation workflow using supported historical test-set rows.
- `Network`: abstract directed facility graph with selected-hub intelligence.
- `Bottlenecks`: validated Phase 8 hub and corridor rankings.
- `Interventions`: validated Phase 9 proportional burden-reduction scenarios.
- `Project overview`: validated model progression and operational interpretation.
- `Project / methodology`: data, feature, model, graph, and evidence-boundary explanation.

The frontend reads static copies of validated JSON and CSV artifacts from `public/data`. The application does not retrain models or change analytical outputs. The ETA Explorer uses saved historical predictions rather than claiming arbitrary live inference.

## Data and model provenance

Required application artifacts are stored under `public/data`, including:

- OSRM, CatBoost, engineered graph, Node2Vec, and GraphSAGE metrics;
- saved test-set predictions used by the ETA Explorer;
- full graph nodes and training-history edges;
- hub and corridor rankings;
- intervention scenarios;
- route-type uncertainty and decision outputs.

The abstract network layout does not represent geographic coordinates or road geometry. Structural metrics use the validated training-history graph. The `actual_time / osrm_time > 1.20` value is a diagnostic proxy, not a contractual SLA breach.

## Evidence boundaries

- Network-aware ETA is a GraphSAGE model prediction based on historical prediction-time features.
- Observed actual time is shown only as historical held-out evidence.
- Hub and corridor rankings identify investigation priorities; they do not establish root causes.
- Intervention values are scenario assumptions, not predictions, savings, or revenue recovery.
- FTL versus Carting evidence is sparse and observational; the product preserves the `NO CONFIDENT RECOMMENDATION` conclusion.
- The dataset does not contain live traffic, capacity, staffing, cost, revenue, or contractual SLA fields.

## Verification

See `verification_report.md` for build, browser-flow, responsive-layout, screenshot, and known-limitation checks.
