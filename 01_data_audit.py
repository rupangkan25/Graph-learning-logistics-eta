from pathlib import Path
import pandas as pd
import numpy as np

PROJECT_DIR = Path(__file__).resolve().parent
DATA_PATH = PROJECT_DIR / "delivery_data.csv"
OUTPUT_PATH = PROJECT_DIR / "canonical_od_legs_phase1.csv"
LEAKAGE_BLACKLIST = {
    "actual_time",
    "segment_actual_time",
    "factor",
    "segment_factor",
    "start_scan_to_end_scan",
    "od_end_time",
    "future_cutoff_timestamp",
    "future_route_progress",
    "post_prediction_actual_distance",
}

df = pd.read_csv(DATA_PATH)
raw_column_count = len(df.columns)
for c in ["trip_creation_time","od_start_time","od_end_time","cutoff_timestamp"]:
    # The source contains both second and microsecond timestamp precision.
    df[c] = pd.to_datetime(df[c], errors="coerce", format="mixed")

print("Rows:", len(df))
print("Columns:", len(df.columns))
print("Unique trips:", df["trip_uuid"].nunique())
print("Unique facilities:", pd.unique(pd.concat([df["source_center"],df["destination_center"]])).size)
print("Unique OD pairs:", df[["source_center","destination_center"]].drop_duplicates().shape[0])

od_cols = ["trip_uuid","source_center","destination_center","od_start_time","od_end_time"]
df["od_leg_id"] = df[od_cols].astype(str).agg("|".join, axis=1)

df["_cutoff_valid"] = df["cutoff_timestamp"].notna()
df["_is_cutoff_rank"] = (~df["is_cutoff"].fillna(False).astype(bool)).astype(int)
df["_raw_row_index"] = np.arange(len(df))

ordered = df.sort_values(
    ["od_leg_id","_cutoff_valid","cutoff_timestamp","_is_cutoff_rank","_raw_row_index"],
    ascending=[True,False,True,True,True],
    na_position="last"
)
# Select complete raw records. groupby().first() can combine non-null values
# from different observations and create a row that never existed in the CSV.
canonical = ordered.drop_duplicates("od_leg_id", keep="first").copy()
canonical["canonical_selection_fallback"] = canonical["cutoff_timestamp"].isna()
canonical["delay_ratio"] = canonical["actual_time"] / canonical["osrm_time"]

print("Canonical OD legs:", len(canonical))
print("OD legs needing fallback:", canonical["canonical_selection_fallback"].sum())
print("Exact duplicate rows:", df.duplicated().sum())
print("Negative segment_actual_time:", (df["segment_actual_time"] < 0).sum())

for threshold in [1.0,1.2,1.5,2.0,3.0,5.0,10.0]:
    print(f"DelayRatio > {threshold}: {(canonical['delay_ratio'] > threshold).mean():.3%}")

pair_types = df.groupby(["source_center","destination_center"])["route_type"].nunique()
print("OD pairs with both FTL and Carting:", (pair_types == 2).sum())

assert canonical["od_leg_id"].is_unique
assert canonical["_raw_row_index"].is_unique
assert canonical["_raw_row_index"].notna().all()
assert set(LEAKAGE_BLACKLIST) - set(df.columns) == {
    "future_cutoff_timestamp",
    "future_route_progress",
    "post_prediction_actual_distance",
}
print("Leakage blacklist declared; no feature matrix constructed in Phase 1")

drop_cols = ["_cutoff_valid", "_is_cutoff_rank"]
canonical = canonical.drop(columns=drop_cols)
canonical.to_csv(OUTPUT_PATH, index=False)

train = df[df["data"] == "training"]
test = df[df["data"] == "test"]
duplicate_trip_cutoff = df.groupby(["trip_uuid", "cutoff_timestamp"]).size()
summary = {
    "raw_rows": len(df),
    "columns": raw_column_count,
    "unique_trip_uuid": df["trip_uuid"].nunique(),
    "unique_od_legs": df["od_leg_id"].nunique(),
    "unique_facilities": pd.unique(
        pd.concat([df["source_center"], df["destination_center"]])
    ).size,
    "unique_od_pairs": df[["source_center", "destination_center"]].drop_duplicates().shape[0],
    "unique_route_schedules": df["route_schedule_uuid"].nunique(),
    "ftl_rows": int((df["route_type"] == "FTL").sum()),
    "carting_rows": int((df["route_type"] == "Carting").sum()),
    "exact_duplicate_rows": int(
        df.drop(columns=["od_leg_id", "_cutoff_valid", "_is_cutoff_rank", "_raw_row_index"])
        .duplicated()
        .sum()
    ),
    "missing_cutoff_timestamp_after_parsing": int(df["cutoff_timestamp"].isna().sum()),
    "negative_segment_actual_time": int((df["segment_actual_time"] < 0).sum()),
    "zero_segment_actual_time": int((df["segment_actual_time"] == 0).sum()),
    "multi_leg_trips": int((df.groupby("trip_uuid")["od_leg_id"].nunique() > 1).sum()),
    "max_od_legs_per_trip": int(df.groupby("trip_uuid")["od_leg_id"].nunique().max()),
    "od_legs_without_cutoff_timestamp": int(canonical["canonical_selection_fallback"].sum()),
    "delay_ratio_gt_1.0": float((canonical["delay_ratio"] > 1.0).mean()),
    "delay_ratio_gt_1.2": float((canonical["delay_ratio"] > 1.2).mean()),
    "delay_ratio_gt_1.5": float((canonical["delay_ratio"] > 1.5).mean()),
    "delay_ratio_gt_2.0": float((canonical["delay_ratio"] > 2.0).mean()),
    "delay_ratio_gt_3.0": float((canonical["delay_ratio"] > 3.0).mean()),
    "delay_ratio_gt_5.0": float((canonical["delay_ratio"] > 5.0).mean()),
    "delay_ratio_gt_10.0": float((canonical["delay_ratio"] > 10.0).mean()),
    "od_pairs_with_both_ftl_carting": int((pair_types == 2).sum()),
    "rows_in_duplicate_trip_cutoff_groups": int(
        duplicate_trip_cutoff[duplicate_trip_cutoff > 1].sum()
    ),
    "duplicate_trip_cutoff_groups": int((duplicate_trip_cutoff > 1).sum()),
    "train_rows": len(train),
    "test_rows": len(test),
    "train_test_trip_overlap": len(set(train["trip_uuid"]) & set(test["trip_uuid"])),
}
pd.DataFrame(summary.items(), columns=["metric", "value"]).to_csv(
    PROJECT_DIR / "phase1_audit_summary.csv", index=False
)
print("Saved canonical_od_legs_phase1.csv")
print("Saved phase1_audit_summary.csv")
