
from pathlib import Path
import pandas as pd

BASE = Path(r"E:\Projekty\LondonBikeAnalytics")
files = sorted((BASE / "data" / "processed").glob("bikepoints_*.csv"))

df = pd.read_csv(files[-1])

df["capacity_difference"] = (
    df["total_docks"]
    - df["bikes_available"]
    - df["empty_docks"]
)

print("\nRozkład różnic:")
print(df["capacity_difference"].value_counts().sort_index())

print("\nPrzykładowe stacje z niezgodnościami:")
cols = [
    "station_name", "total_docks",
    "bikes_available", "empty_docks",
    "capacity_difference"
]

print(
    df.loc[df["capacity_difference"] != 0, cols]
      .head(20)
      .to_string(index=False)
)

print("\nStatystyki:")
print(df["capacity_difference"].describe())

output = BASE / "data" / "quality" / "capacity_analysis.csv"
df.to_csv(output, index=False, encoding="utf-8-sig")

print(f"\nZapisano: {output}")
