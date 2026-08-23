# Data Availability

The raw operational dataset is not included in this public repository. It contains project-specific logistics observations and must be supplied privately by an authorized user.

## Required private inputs

The Phase 1 script expects a repository-root file named `delivery_data.csv`. The source contains trip-level observations with fields used by the existing pipeline, including:

- `trip_uuid`
- `source_center`
- `destination_center`
- `route_type`
- `route_schedule_uuid`
- `trip_creation_time`
- `od_start_time`
- `od_end_time`
- `cutoff_timestamp`
- `actual_time`
- `osrm_time`
- `osrm_distance`
- `is_cutoff`

The exact feature contract and exclusions are defined in the Phase 2 feature dictionary and leakage audit. Do not infer a substitute schema from this summary.

## Reproduction

1. Obtain the dataset through the appropriate private data-owner process.
2. Place it at the repository root as `delivery_data.csv`, or update the input path in a private local configuration.
3. Run the existing phase scripts in order from Phase 1 through Phase 10.
4. Build or run the application after the validated static artifacts are available under `12_network_intelligence_app/public/data`.
5. Regenerate the paper with `python 13_research_paper/generate_paper.py`.

Raw data, trained model binaries, and large prediction files are excluded by the root `.gitignore`. The generated paper figures and summary tables are intentionally retained because they are derived presentation artifacts, not raw observations.

## Privacy and licensing

Do not commit personal information, credentials, API keys, private URLs, confidential operational fields, or data covered by a non-redistribution agreement. A public release should contain only legally redistributable source code, documentation, sanitized summary results, and approved derived assets.
