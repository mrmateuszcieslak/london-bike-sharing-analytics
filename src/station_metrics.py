
from pathlib import Path
import pandas as pd

BASE = Path(r"E:\Projekty\LondonBikeAnalytics")
files = sorted((BASE / "data" / "processed").glob("bikepoints_*.csv"))
df = pd.read_csv(files[-1])

# Pojemność możliwa do zaobserwowania w danych
df["observable_capacity"] = (
    df["bikes_available"] + df["empty_docks"]
)

# Udział dostępnych rowerów
df["bike_availability_pct"] = (
    df["bikes_available"]
    .div(df["observable_capacity"].replace(0, float("nan")))
    .mul(100)
)

# Różnica pojemności
df["capacity_difference"] = (
    df["total_docks"] - df["observable_capacity"]
)

# Status na podstawie bieżącego pomiaru
df["station_status"] = "AVAILABLE"

df.loc[
    df["bikes_available"] == 0,
    "station_status"
] = "EMPTY"

df.loc[
    (df["empty_docks"] == 0) &
    (df["bikes_available"] > 0),
    "station_status"
] = "FULL"

df.loc[
    df["observable_capacity"] == 0,
    "station_status"
] = "NO_CAPACITY"

print("\nStatusy stacji:")
print(df["station_status"].value_counts())

print("\nŚrednia dostępność rowerów (%):")
print(round(df["bike_availability_pct"].mean(), 2))

output = BASE / "data" / "processed" / "station_metrics.csv"
df.to_csv(output, index=False, encoding="utf-8-sig")

print("\nZapisano:", output)
