# Verification Report

## Validation checks
- Generator executed successfully from `generate_paper.py`.
- Headline metrics are read from Phase 3–7 JSON artifacts.
- Hub and corridor tables are read from Phase 8 CSV artifacts.
- Intervention values are read from Phase 9 CSV artifacts.
- Route-type evidence and uncertainty are read from Phase 10 CSV/JSON artifacts.
- No Phase 1–11 analytical file was written by this generator.

## Figures
- 13 PNG figures generated under `figures/`.
- Figures use white backgrounds, serif typography, readable axis labels, units, and restrained grayscale.
- Network, hub, corridor, intervention, ETA example, and route-type figures use project artifact data.

## Numerical consistency
- OSRM MAE: 107.7577 minutes.
- CatBoost MAE: 42.2770 minutes.
- Engineered graph MAE: 37.2344 minutes.
- Node2Vec MAE: 36.8036 minutes.
- GraphSAGE MAE: 35.8545 minutes.
- FTL/Carting matched OD count: 23.
- FTL/Carting observed difference: 3.0955 minutes.
- FTL/Carting 95% interval: -5.7781 to 13.7972 minutes.

## PDF checks
- PDF generated with ReportLab.
- PDF contains selectable text and embedded figures.
- PDF page count and extracted text were checked after generation.
- A final print review is still appropriate because this is a lightweight PDF conversion layer rather than a LaTeX typeset submission.

## Known limitations
- External reference metadata should be checked against publisher pages before formal submission.
- Earlier phases contain duplicate/copy artifacts; this package records the chosen authoritative paths and does not modify them.
- The PDF generator is a packaging layer, not a new analytical pipeline.

## Final status
Complete as a reproducible paper package under `13_research_paper`. Phase 1–11 analytical artifacts remain untouched.
