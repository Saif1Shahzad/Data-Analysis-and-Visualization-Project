import pandas as pd

# Load combined dataset
df = pd.read_csv("./data_clean/final_resilience_dataset_with_disastertype.csv")

# Make a copy for long format
long_rows = []

for idx, row in df.iterrows():
    iso = row["iso3"]
    year = row["year"]
    combined = row["disaster_type"]

    # If no disaster, append a single row
    if combined == "None" or pd.isna(combined):
        long_rows.append({
            "iso3": iso,
            "year": year,
            "disaster_type": "None"
        })
        continue
    
    # Split by comma into separate disaster types
    types = [x.strip() for x in combined.split(",")]

    for t in types:
        long_rows.append({
            "iso3": iso,
            "year": year,
            "disaster_type": t
        })

# Convert to a DataFrame
df_long = pd.DataFrame(long_rows)

# Save it
df_long.to_csv("./data_clean/final_resilience_dataset_disastertype_long.csv", index=False)

print("DONE — long-format disaster type file created!")
print(df_long.head(20))
