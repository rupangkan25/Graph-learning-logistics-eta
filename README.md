# Graph Learning for Network-Aware ETA Prediction

A network-aware ETA prediction and logistics intelligence system that evaluates whether graph structure and learned graph representations can improve routing-engine travel-time estimates.

Routing engines estimate travel time from road-network information, but observed operational travel time can differ substantially. This project investigates whether conventional ML and graph learning can reduce that gap and whether the resulting network information can identify operational investigation priorities.

> **Data status:** Raw operational data and trained model binaries are not included in this public release. See [`data/README.md`](data/README.md).

## Results

All results below are from the frozen test split of 7,421 canonical OD legs.

| Model | MAE | RMSE | ±15% Accuracy |
|---|---:|---:|---:|
| OSRM | 107.76 min | 248.14 min | 4.38% |
| CatBoost | 42.28 min | 100.90 min | 36.60% |
| CatBoost + Graph | 37.23 min | 93.24 min | 40.83% |
| Node2Vec | 36.80 min | 92.35 min | 41.10% |
| GraphSAGE | **35.85 min** | 98.19 min | **48.20%** |

GraphSAGE provides the best MAE and ±15% accuracy among the evaluated models. Node2Vec has better RMSE and upper-tail metrics and is simpler operationally, so the result is a measured trade-off rather than universal GraphSAGE superiority.

## Architecture

```text
Raw data
  ↓
Canonical OD legs
  ↓
Leakage-safe feature pipeline
  ↓
OSRM baseline
  ↓
Conventional ML
  ↓
Facility graph
  ↓
Engineered graph features
  ↓
Node2Vec / GraphSAGE
  ↓
ETA intelligence
  ↓
Network bottleneck analysis
  ↓
Intervention / decision support
```

The canonicalization stage defines one modeling record per observed origin-destination leg. The prediction pipeline restricts features to information available at prediction time. The graph stages add structural and historical corridor context without allowing validation or test targets to update the graph. The final application presents ETA comparisons, network investigation priorities, and hypothetical burden-reduction scenarios.

## Key Figures

![Model MAE progression](13_research_paper/figures/fig02_mae_progression.png)

![Within ±15% accuracy progression](13_research_paper/figures/fig03_accuracy_progression.png)

![Observed network structure](13_research_paper/figures/fig05_network_structure.png)

![Hub exposure and burden](13_research_paper/figures/fig06_hub_exposure_burden.png)

## Project Phases

| Phase | Scope |
|---|---|
| 1 | Data audit and canonicalization |
| 2 | Prediction-time feature pipeline |
| 3 | OSRM baseline |
| 4 | Conventional ML |
| 5 | Graph construction and engineered graph features |
| 6 | Node2Vec |
| 7 | GraphSAGE |
| 8 | Network bottleneck analysis |
| 9 | Intervention analysis |
| 10 | FTL vs Carting decision framework |
| 11 | Strategy synthesis |
| 12 | Interactive network intelligence application |
| 13 | Research paper |

The existing phase directories remain the authoritative source layout. They are intentionally not duplicated into a second analytical tree.

## Interactive Demo

The Phase 12 application demonstrates:

- historical OSRM versus network-aware ETA comparison;
- facility and corridor network exploration;
- bottleneck investigation priorities;
- hypothetical 10%, 20%, and 30% burden-reduction scenarios;
- FTL versus Carting evidence and uncertainty.

**Live demo:** [Graph Learning for Network-Aware ETA Prediction](https://graphbasednetworkintelligence.vercel.app/)

You can also run the application locally using the instructions below.

## How to Run

### A. Analytical pipeline

Install the Python dependencies:

```powershell
python -m pip install -r requirements.txt
```

The phase scripts are run sequentially from the repository root and expect the private input data described in [`data/README.md`](data/README.md). They write outputs to the existing `phase*_outputs/` directories. The pipeline is intentionally not run as part of the public application startup.

### B. Interactive website

```powershell
cd 12_network_intelligence_app
npm install
npm run dev
```

Open the local URL printed by Vite. The current package command is `npm run dev`; the app uses static validated artifacts under `12_network_intelligence_app/public/data`.

### C. Research paper

The formal paper is available at [`13_research_paper/paper.pdf`](13_research_paper/paper.pdf). To regenerate its figures and PDF after restoring the required local artifacts:

```powershell
python 13_research_paper/generate_paper.py
```

## Research Paper

The paper covers the methodology, leakage controls, experimental design, model progression, graph-learning evaluation, network analysis, intervention scenarios, route-type analysis, evidence boundaries, and reproducibility map.

- [`paper.pdf`](13_research_paper/paper.pdf)
- [`paper.md`](13_research_paper/paper.md)
- [`source_traceability.md`](13_research_paper/source_traceability.md)

## Limitations

This is a historical-data decision-support study, not a live ETA service. The graph is an observed facility-transition graph rather than a geographic road map. Model associations do not establish causal delay mechanisms. Intervention values are proportional planning scenarios, not savings forecasts. FTL versus Carting remains **No confident recommendation** because same-OD evidence is sparse and its uncertainty interval crosses zero.

See [`docs/limitations.md`](docs/limitations.md) and [`docs/methodology.md`](docs/methodology.md) for detail.

## Repository Map

- `01_data_audit.py` through `10_route_type_decision_framework.py`: phase scripts.
- `phase*_outputs/`: validated reports and result artifacts.
- `11_strategy_memo/`: integrated operational interpretation.
- `12_network_intelligence_app/`: Phase 12 website.
- `13_research_paper/`: formal paper, figures, tables, and traceability.
- `docs/`: public-facing methodology and architecture documentation.
- `data/`: private-data requirements and redistribution boundary.

## License Boundary

The application and documentation can be licensed separately from private source data and third-party dependencies. No blanket open-source license is asserted for data that cannot legally be redistributed. See [`LICENSE`](LICENSE).
