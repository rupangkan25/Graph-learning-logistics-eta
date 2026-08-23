# Phase 12 Verification Report

**Application:** Graph Learning for Network-Aware ETA Prediction  
**Verification date:** 22 August 2026  
**Local URL:** `http://127.0.0.1:5173`

## Build

- `npm.cmd install` completed successfully.
- `npm.cmd run build` completed successfully with Vite.
- Source artifacts from Phases 1–11 remain outside the app and were not modified.

## Browser verification

Verified with Playwright using the installed local Google Chrome executable at a desktop viewport of 1440×1000 and a mobile viewport of 390×844.

| Flow | Result |
|---|---|
| Initial application load | Pass |
| Executive overview renders real metric artifacts | Pass |
| Navigate to ETA intelligence | Pass |
| Search/select a historical OD leg | Pass |
| ETA values update after selecting another row | Pass |
| Navigate to network explorer | Pass |
| Select a facility from the lookup list | Pass |
| Selected facility metrics and connected corridors render | Pass |
| Navigate to bottleneck/corridor intelligence | Pass |
| Navigate to intervention simulator | Pass |
| Switch hub/corridor mode | Pass |
| Select a priority corridor and render scenarios | Pass |
| Navigate to FTL vs Carting | Pass |
| No-confident-recommendation decision is visible | Pass |
| Navigate to methodology | Pass |
| Mobile navigation opens and reaches ETA intelligence | Pass |
| Console errors / uncaught page errors during test | None |

## Screenshot inventory

Screenshots are stored in `screenshots/`:

- `overview.png`
- `eta.png`
- `network.png`
- `bottlenecks.png`
- `intervention.png`
- `route-type.png`
- `methodology.png`
- `mobile-overview.png`
- `mobile-eta.png`

## Artifact checks

Displayed headline values are loaded from the validated artifacts:

- OSRM test MAE: 107.7577 minutes; ±15% accuracy: 4.379%.
- CatBoost test MAE: 42.2770 minutes; ±15% accuracy: 36.599%.
- CatBoost + engineered graph test MAE: 37.2344 minutes; ±15% accuracy: 40.830%.
- CatBoost + Node2Vec test MAE: 36.8036 minutes; ±15% accuracy: 41.100%.
- GraphSAGE test MAE: 35.8545 minutes; ±15% accuracy: 48.201%.
- Top hub and corridor tables load directly from Phase 8 CSV outputs.
- Intervention scenarios load directly from the Phase 9 scenario CSV.
- FTL vs Carting uncertainty and overall decision load from Phase 10 outputs.

## Evidence boundaries preserved

The interface explicitly labels:

- the ETA screen as an offline historical demonstration;
- observed actual time separately from model predictions;
- the 1.20 ratio as a diagnostic proxy rather than an SLA breach;
- intervention outcomes as hypothetical scenario assumptions;
- GraphSAGE route-type contrasts as model-derived and non-causal;
- network rankings as prioritization evidence, not root-cause proof;
- absent live, cost, revenue, staffing, capacity, and SLA data.

## Known limitations

- The network SVG intentionally displays a readable sample of the full graph rather than all 1,657 facilities and 2,783 corridors at once.
- The ETA page is a validated-row demonstration and does not claim arbitrary live inference.
- The app uses copied static artifacts for local reproducibility; refreshing upstream analytical outputs requires an intentional data-copy step.
- `npm install` reports dependency audit findings from the current frontend dependency tree; these do not affect the validated analytical outputs.

## Phase 12 visual redesign verification

**Redesign verification date:** 22 August 2026

- Reworked the visual system toward a restrained operations-workspace layout: flatter surfaces, editorial hierarchy, fewer card treatments, and less decorative dashboard styling.
- Corrected the Network Explorer count binding to use `full_nodes`, `full_edges`, `training_nodes`, and `training_edges`. The rendered view now shows `1.7K facilities · 2.8K directed corridors` and explicitly distinguishes the training-history graph used for structural metrics.
- Rebuilt screenshots after redesign:
  - `screenshots/executive-overview-redesign.png`
  - `screenshots/eta-intelligence-redesign.png`
  - `screenshots/network-explorer-redesign.png`
  - `screenshots/bottlenecks-and-corridors-redesign.png`
  - `screenshots/intervention-simulator-redesign.png`
  - `screenshots/ftl-vs-carting-redesign.png`
  - `screenshots/methodology-redesign.png`
  - `screenshots/mobile-overview-redesign.png`
  - `screenshots/mobile-network-redesign.png`
- Full navigation sweep: all seven views rendered successfully.
- ETA search/select: passed.
- Network facility selection: passed.
- Intervention hub/corridor mode: passed.
- FTL vs Carting decision display: passed.
- Mobile navigation and responsive network view: passed with no horizontal overflow at 390px.
- Browser console errors: none.
- Uncaught page errors: none.

## Latest workspace redesign verification

- Replaced the previous dark-teal/orange editorial visual language with a neutral internal operations workspace.
- Removed the oversized colored hero treatment and decorative serif typography.
- Applied a compact sans-serif type system, light navigation rail, neutral surfaces, restrained blue interaction color, and denser evidence-led layouts across all views.
- Preserved all existing interactions, data bindings, validated metrics, and evidence-boundary labels.
- Desktop review completed for Executive overview, ETA intelligence, Network explorer, Bottlenecks & corridors, Intervention simulator, FTL vs Carting, and Methodology.
- Desktop horizontal overflow: none across all seven views.
- Production build after redesign: passed.

## ETA-first product verification

- Primary landing view is now `Explore ETA`.
- Source, destination, and route-type selectors are populated from supported historical test-set rows.
- Selecting a supported journey displays the historical OSRM estimate, GraphSAGE network-aware ETA, model difference, observed held-out actual, and contextual evidence.
- The selected source/destination is highlighted in the abstract directed network sample; no geographic coordinates are implied.
- Corridor evidence explicitly falls back to `Limited historical corridor evidence` when no priority-corridor record is available.
- Clicking a visible network facility routes to the dedicated Network view and opens facility intelligence.
- Unsupported model combinations display an explicit unavailable-prediction message rather than fabricated values.
- Navigation labels now reflect the product hierarchy: Explore ETA, Network, Bottlenecks, Interventions, Route decisions, Project overview, and Project / methodology.
- Final browser checks found no `NaN` or `undefined` values, no prohibited Delhivery product branding in the Phase 12 source/UI, no decorative historical date strings, no console errors, and no uncaught page errors.
- Mobile ETA Explorer at 390px has no horizontal overflow.

## Final product-language and hierarchy refinement

### Changes implemented

- Reframed the overview around routing baseline, network-aware ETA improvement, and operational investigation priorities.
- Added a prominent per-journey comparison of observed actual, OSRM error, GraphSAGE error, absolute-error reduction, and separate GraphSAGE adjustment versus OSRM.
- Replaced prominent graph terminology with operations-facing language such as recorded journeys, excess travel-time burden, direct network connections, network brokerage, and routes between facilities.
- Made the Network Explorer facility profile answer why a facility matters and what to investigate, while retaining technical definitions in compact detail text.
- Added a burden-concentration bar chart to Bottlenecks and kept the validated ranking/table as the detailed view.
- Reworded Intervention scenarios around hypothetical reduction in measured excess travel-time burden without financial or production claims.
- Made facility labels unique and readable by adding the deterministic three-letter suffix where six-digit facility codes collide; full IDs remain visible only for traceability.
- Removed graph-learning/project-phase language from the primary shell and product pages; technical provenance remains on Project / methodology.
- Removed serif styling from compact product headings.

### Browser verification

Tested with Chrome at `1440x1000` against `http://127.0.0.1:5173`.

- All seven navigation pages rendered.
- ETA displayed observed actual, OSRM error, GraphSAGE error, separate model adjustment, and dynamic improvement statement.
- Network facility search returned a unique friendly label and selected `Facility 421302 - AAG`; profile showed `1,404 journeys`, `257,908.6 min`, `53 connections`, and high brokerage.
- Bottlenecks rendered the burden-concentration chart and diagnostic-threshold note.
- Intervention rendered three dynamic scenario rows and the burden remaining/recovered chart.
- Route decisions rendered all 23 matched pairs, pair details, the visual confidence interval, and the actionable-evidence section.
- No console errors or uncaught page errors were observed.
- No visible `NaN`, `undefined`, or `Delhivery` values were observed.
- Final screenshots are stored under `screenshots/final-*.png`.

### Artifact integrity

Only Phase 12 presentation files were changed: `src/main.jsx`, `src/styles.css`, and this verification report. No Phase 1–11 scripts, datasets, model artifacts, predictions, metrics, rankings, thresholds, or validated analytical outputs were modified.
