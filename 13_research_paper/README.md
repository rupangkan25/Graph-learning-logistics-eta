# Research Paper Package

This directory contains the formal technical paper for **Graph Learning for Network-Aware ETA Prediction**.

## Contents
- `paper.md`: source manuscript.
- `paper.pdf`: generated printable PDF.
- `figures/`: artifact-backed academic figures.
- `tables/`: CSV tables generated from validated outputs.
- `source_traceability.md`: mapping from paper claims to exact phase artifacts.
- `verification_report.md`: quality-control record.

## Reproducibility
Run `python 13_research_paper/generate_paper.py` from the repository root. The generator resolves the project root relative to its own location, reads Phase 1–10 artifacts from their existing relative locations, creates figures and tables, and rebuilds the Markdown/PDF. It does not retrain models or modify analytical outputs. External references are listed in the manuscript and should be verified against the cited publications before formal submission.

## Evidence boundary
All numerical findings are historical, frozen-artifact results. Model-derived estimates are not causal effects. Intervention values are hypothetical proportional scenarios, and the route-type conclusion remains No confident recommendation.
