# Disaster Resilience Data Analysis & Visualization

Curates, cleans, and fuses World Bank, UNDP HDI, and EM-DAT data into country-year resilience panels for analysis and Tableau storytelling.

## Quick Links

- Pipeline: [Data Pipeline](README.md#L23-L40)
- Run locally: [Getting Started](README.md#L42-L56)
- Outputs: [Outputs](README.md#L58-L64)

## Scope at a Glance

- **Goal:** Quantify and visualize how economic capacity, human development, and hazard exposure interact over time.
- **Coverage:** 1990–2024, country-level panels aligned on ISO3 + year.
- **Uses:** Trend analysis, resilience scoring, dashboarding, and feature engineering for predictive work.
- **Deliverables:** Ready-to-join tidy CSVs, Tableau workbook, and reproducible ETL scripts/notebooks.

## Highlights & Early Findings

- Countries with sustained HDI growth often show reduced disaster fatalities per event after a 5–10 year lag (see [feature_engineering.ipynb](notebooks/feature_engineering.ipynb)).
- GDP growth volatility correlates with higher affected counts, hinting at economic fragility during hazard years.
- Hazard mix matters: flood- and storm-heavy profiles differ sharply from quake-driven profiles in recovery patterns; see the long-form labels in [data_clean/final_resilience_dataset_disastertype_long.csv](data_clean/final_resilience_dataset_disastertype_long.csv).
- Data gaps: EM-DAT damage estimates are sparse; rely on fatalities/affected for cross-country comparability.

## Why This Matters

- Disasters are rising in frequency; aligning socioeconomic baselines with hazard exposure clarifies where capacity is improving or stalled.
- Long, tidy panels make it easy to plug into forecasting models and dashboards without bespoke cleaning each time.
- Hazard-type lenses help distinguish chronic (flood/storm) from episodic (quake/volcano) stressors, informing tailored policy responses.

## Repo Map

- [data_raw/](data_raw/) — source CSVs (World Bank GDP/population/growth/per-capita, UNDP HDI 1990–2024, EM-DAT disasters).
- [data_clean/](data_clean/) — processed outputs (core, imputed, disaster-type enriched panels).
- [src/](src/) — pandas ETL scripts.
- [notebooks/](notebooks/) — preprocessing, feature engineering, quick analyses.
- [tableau/](tableau/) — packaged workbook for visuals.
- [report/](report/) — written report assets.

## Data Pipeline

1. World Bank indicators → long format (ISO3, year) for population, GDP (current), GDP per capita, GDP growth ([src/merge_script.py](src/merge_script.py)).
2. UNDP HDI → filter `indicatorCode == "hdi"`, keep ISO3 + year + value.
3. EM-DAT → aggregate disasters per country-year (counts, fatalities, affected, economic_loss).
4. Merge all sources → [data_clean/final_resilience_dataset.csv](data_clean/final_resilience_dataset.csv).
5. Impute gaps → [data_clean/final_resilience_dataset_imputed.csv](data_clean/final_resilience_dataset_imputed.csv).
6. Attach disaster-type labels per year ([src/disaster_type_Concat.py](src/disaster_type_Concat.py)) → [data_clean/final_resilience_dataset_with_disastertype.csv](data_clean/final_resilience_dataset_with_disastertype.csv).
7. Expand to long-form hazard labels ([src/disaster_type_long_concat.py](src/disaster_type_long_concat.py)) → [data_clean/final_resilience_dataset_disastertype_long.csv](data_clean/final_resilience_dataset_disastertype_long.csv).

## Getting Started

- **Prereqs:** Python 3.10+. Install deps: `pip install -r requirements.txt` (pandas, numpy, country_converter, jupyter).
- **Run ETL:**

  ```bash
  python src/merge_script.py
  python src/disaster_type_Concat.py
  python src/disaster_type_long_concat.py
  ```

- **Explore:**
  - [preprocessing.ipynb](notebooks/preprocessing.ipynb) — cleaning and EDA.
  - [feature_engineering.ipynb](notebooks/feature_engineering.ipynb) — derive and inspect resilience features.

## Outputs

- Core panel: [data_clean/final_resilience_dataset.csv](data_clean/final_resilience_dataset.csv)
- Imputed panel: [data_clean/final_resilience_dataset_imputed.csv](data_clean/final_resilience_dataset_imputed.csv)
- Disaster-type enriched: [data_clean/final_resilience_dataset_with_disastertype.csv](data_clean/final_resilience_dataset_with_disastertype.csv)
- Long disaster-type view: [data_clean/final_resilience_dataset_disastertype_long.csv](data_clean/final_resilience_dataset_disastertype_long.csv)

## How to Read the Data

- `iso3`, `year` are the join keys across all outputs.
- Economic strength: `gdp_current`, `gdp_per_capita`, `gdp_growth` (World Bank).
- Demographic scale: `population` (World Bank).
- Human development: `hdi` (UNDP).
- Hazard impact: `disasters`, `fatalities`, `affected`, `economic_loss` (EM-DAT aggregates).
- Hazard labels: `disaster_type` (wide) and long-form rows in [data_clean/final_resilience_dataset_disastertype_long.csv](data_clean/final_resilience_dataset_disastertype_long.csv).

## Notes & Caveats

- Keep raw files under `data_raw/` with expected filenames; scripts assume these paths.
- EM-DAT cleaning aggregates totals per country-year; refine if you need hazard-specific severity metrics.
- Document any imputation logic you apply to match [data_clean/final_resilience_dataset_imputed.csv](data_clean/final_resilience_dataset_imputed.csv).

## Contribution Checklist

- Add new scripts under `src/` and prefer tidy/long outputs.
- Update this README when adding sources or derived features.
- Export Tableau updates into `tableau/`; place supporting images in `images/`.
