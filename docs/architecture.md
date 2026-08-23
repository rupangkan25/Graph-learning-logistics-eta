# Technical Architecture

The repository keeps the validated phase artifacts in their original locations to preserve reproducibility and avoid duplicate copies.

```text
Private raw data
    ↓
01_data_audit.py
    ↓
02_canonical_od_leg_pipeline.py
    ↓
03_osrm_baseline.py
    ↓
04_conventional_ml.py
    ↓
05_graph_features.py
    ↓
06_node2vec.py
    ↓
07_graphsage.py
    ↓
08_network_bottlenecks.py
    ↓
09_intervention_analysis.py
    ↓
10_route_type_decision_framework.py
    ↓
12_network_intelligence_app
    ↓
13_research_paper
```

The Phase 12 website consumes static validated artifacts from its own `public/data` directory. It does not retrain models. The research paper generator reads the phase outputs, writes derived figures/tables under `13_research_paper`, and creates the PDF.

The public release boundary is:

- source scripts and documentation may be published after legal review;
- raw data, model binaries, and large prediction files remain private unless explicitly cleared;
- derived summary tables, figures, and the paper may be published when their source and licensing status is approved.
