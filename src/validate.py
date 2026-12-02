
from pathlib import Path
from datetime import datetime, timezone
import pandas as pd

BASE_DIR = Path(r"E:\Projekty\LondonBikeAnalytics")
DATA_DIR = BASE_DIR / "data" / "processed"
QUALITY_DIR = BASE_DIR / "data" / "quality"

QUALITY_DIR.mkdir(parents=True, exist_ok=True)

files = sorted(DATA_DIR.glob("bikepoints_*.csv"))

if not files:
    raise FileNotFoundError("Nie znaleziono plików CSV.")

latest_file = files[-1]
df = pd.read_csv(latest_file)

print(f"Analizowany plik: {latest_file.name}")
print(f"Liczba rekordów: {len(df)}")
print(f"Liczba kolumn: {len(df.columns)}")

# 1. Braki danych
missing = df.isna().sum()

# 2. Duplikaty identyfikatorów
duplicates = df["station_id"].duplicated().sum()

# 3. Niepoprawne wartości
numeric_cols = [
    "bikes_available",
    "empty_docks",
    "total_docks"
]

for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

invalid_negative = (
    df[numeric_cols].lt(0).any(axis=1)
)

invalid_capacity = (
    (df["total_docks"] <= 0) |
    (df["bikes_available"] > df["total_docks"]) |
    (df["empty_docks"] > df["total_docks"])
)

# 4. Sprawdzenie współrzędnych Londynu
invalid_location = (
    ~df["latitude"].between(51.2, 51.8) |
    ~df["longitude"].between(-0.6, 0.4)
)

# 5. Kontrola spójności liczby rowerów
capacity_difference = (
    df["total_docks"] -
    df["bikes_available"] -
    df["empty_docks"]
)

# Różnica nie zawsze oznacza błąd:
# mogą występować doki niedostępne lub różnice w API.

issues = {
    "missing_values": int(missing.sum()),
    "duplicate_station_ids": int(duplicates),
    "negative_rows": int(invalid_negative.sum()),
    "invalid_capacity_rows": int(invalid_capacity.sum()),
    "invalid_location_rows": int(invalid_location.sum()),
    "capacity_mismatch_rows": int(
        capacity_difference.fillna(0).ne(0).sum()
    )
}

report = pd.DataFrame(
    issues.items(),
    columns=["check", "count"]
)

report_path = QUALITY_DIR / "data_quality_report.csv"
report.to_csv(report_path, index=False)

print("\n=== RAPORT JAKOŚCI DANYCH ===")
print(report.to_string(index=False))
print("\nBraki według kolumn:")
print(missing.to_string())
print(f"\nRaport zapisany: {report_path}")
