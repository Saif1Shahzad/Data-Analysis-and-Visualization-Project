import pandas as pd

import utils.transport
import utils.session
# ============================================================
# 1) Load final resilience dataset
# ============================================================
final = pd.read_csv("./data_clean/final_resilience_dataset_imputed.csv")

# ============================================================
# 2) Load EM-DAT raw file (contains Disaster Type)
# ============================================================
emdat = pd.read_csv("./data_raw/undp_hdi_1990_2024.csv")

# Rename columns to standard names (same as your main script)
emdat = emdat.rename(columns={
    "ISO": "iso3",
    "Start Year": "year",
    "Disaster Type": "disaster_type"
})

# Keep only needed columns
emdat = emdat[["iso3", "year", "disaster_type"]]

# Drop rows with no disaster type
emdat = emdat.dropna(subset=["disaster_type"])

# Ensure year is numeric
emdat["year"] = pd.to_numeric(emdat["year"], errors="coerce")

# ============================================================
# 3) Group and combine multiple disaster types per year
# ============================================================
disaster_type_grouped = (
    emdat.groupby(["iso3", "year"])["disaster_type"]
         .apply(lambda x: ", ".join(sorted(x.unique())))
         .reset_index()
)

# ============================================================
# 4) Merge with final dataset
# ============================================================
final_with_types = final.merge(
    disaster_type_grouped,
    on=["iso3", "year"],
    how="left"
)

# Fill missing disaster types
final_with_types["disaster_type"] = final_with_types["disaster_type"].fillna("None")

# ============================================================
# 5) Save updated file
# ============================================================
final_with_types.to_csv(
    "./data_clean/final_resilience_dataset_with_disastertype.csv",
    index=False
)

print("DONE — final_resilience_dataset_with_disastertype.csv created!")
print(final_with_types.head(20))
