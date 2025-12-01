import pandas as pd
import numpy as np
import country_converter as coco
import re

cc = coco.CountryConverter()

# =====================================================================
# 1) UNIVERSAL World Bank cleaner (supports both formats)
# =====================================================================
def clean_wb(filepath, indicator_name="Series Name", indicator_code="Series Code"):
    df = pd.read_csv(filepath)

    # -----------------------------------------------------------
    # 1) Remove region/aggregate rows safely (handles NaN values)
    # -----------------------------------------------------------
    mask = (
        df["Country Code"].notna() &
        df["Country Code"].astype(str).str.fullmatch(r"[A-Z]{3}")
    )
    df = df[mask].copy()

    columns = df.columns.tolist()

    # -----------------------------------------------------------
    # 2) Detect year column format
    # -----------------------------------------------------------
    numeric_year_cols = [c for c in columns if re.fullmatch(r"\d{4}", str(c))]
    bracket_year_cols = [c for c in columns if re.match(r"^\d{4}\s*\[YR\d{4}\]$", str(c))]

    if numeric_year_cols:
        year_cols = numeric_year_cols
        print("✔ Clean WB format detected.")
    elif bracket_year_cols:
        print("✔ Bracket WB format detected — converting.")

        # Convert "1990 [YR1990]" → "1990"
        rename_map = {c: re.search(r"(\d{4})", c).group(1) for c in bracket_year_cols}
        df = df.rename(columns=rename_map)
        year_cols = list(rename_map.values())
    else:
        raise ValueError(f"No valid year columns in file: {filepath}")

    # -----------------------------------------------------------
    # 3) Melt into long format
    # -----------------------------------------------------------
    df_long = df.melt(
        id_vars=["Country Name", "Country Code"],
        value_vars=year_cols,
        var_name="year",
        value_name="value"
    )

    df_long["year"] = pd.to_numeric(df_long["year"], errors="coerce")
    df_long["value"] = pd.to_numeric(df_long["value"], errors="coerce")

    # -----------------------------------------------------------
    # 4) ISO3 is already the Country Code
    # -----------------------------------------------------------
    df_long["iso3"] = df_long["Country Code"]

    return df_long[["iso3", "year", "value"]]

# =====================================================================
# 2) World Bank datasets cleaned + standardized
# =====================================================================
pop = clean_wb("./data_raw/worldbank/population.csv")
pop = pop.rename(columns={"value": "population"})

gdp = clean_wb("./data_raw/worldbank/gdp_current.csv")
gdp = gdp.rename(columns={"value": "gdp_current"})

gdp_pc = clean_wb("./data_raw/worldbank/gdp_per_capita.csv")
gdp_pc = gdp_pc.rename(columns={"value": "gdp_per_capita"})

gdp_growth = clean_wb("./data_raw/worldbank/gdp_growth.csv")
gdp_growth = gdp_growth.rename(columns={"value": "gdp_growth"})

print("POP:\n", pop.head())
print("GDP CURRENT:\n", gdp.head())
print("GDP PC:\n", gdp_pc.head())
print("GDP GROWTH:\n", gdp_growth.head())

# Merge WB into one dataset
wb = (
    pop.merge(gdp, on=["iso3", "year"], how="outer")
       .merge(gdp_pc, on=["iso3", "year"], how="outer")
       .merge(gdp_growth, on=["iso3", "year"], how="outer")
)
print(wb.tail())
# =====================================================================
# 3) Clean UNDP HDI dataset (YOUR real format)
# =====================================================================
emdat = pd.read_csv("./data_raw/emdat_public_table_raw.csv")

# Filter only the main HDI indicator
emdat = emdat[emdat["indicatorCode"] == "hdi"]

# Keep ISO3 + year + value
emdat = emdat[["countryIsoCode", "year", "value"]].rename(
    columns={
        "countryIsoCode": "iso3",
        "value": "hdi"
    }
)

emdat["year"] = pd.to_numeric(emdat["year"], errors="coerce")
emdat["hdi"] = pd.to_numeric(emdat["hdi"], errors="coerce")


# =====================================================================
# 4) Clean EM-DAT disaster dataset (YOUR real format)
# =====================================================================
hdi = pd.read_csv("./data_raw/undp_hdi_1990_2024.csv")

hdi = hdi.rename(columns={
    "ISO": "iso3",
    "Start Year": "year",
    "Total Deaths": "fatalities",
    "Total Affected": "affected",
    "Total Damage ('000 US$)": "economic_loss"
})

# Convert to numeric safely
for col in ["fatalities", "affected", "economic_loss"]:
    if col in hdi.columns:
        hdi[col] = pd.to_numeric(hdi[col], errors="ignore")

hdi["year"] = pd.to_numeric(hdi["year"], errors="coerce")

# Aggregate EM-DAT per country-year
hdi_grouped = hdi.groupby(["iso3", "year"], dropna=True).agg(
    disasters=("iso3", "count"),
    fatalities=("fatalities", "sum"),
    affected=("affected", "sum"),
    economic_loss=("economic_loss", "sum")
).reset_index()


# =====================================================================
# 5) MERGE EVERYTHING
# =====================================================================
final = (
    wb.merge(hdi_grouped, on=["iso3", "year"], how="left")
      .merge(emdat, on=["iso3", "year"], how="left")
)

final = final.sort_values(["iso3", "year"]).reset_index(drop=True)

# =====================================================================
# 6) EXPORT
# =====================================================================
final.to_csv("./data_clean/final_resilience_dataset.csv", index=False)

print("DONE — final_resilience_dataset.csv created!")
print(final.head())
