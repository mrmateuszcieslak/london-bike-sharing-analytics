
from pathlib import Path
from datetime import datetime, timezone
import json
import requests
import pandas as pd

BASE_DIR = Path(r"E:\Projekty\LondonBikeAnalytics")
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

RAW_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

URL = "https://api.tfl.gov.uk/BikePoint"

response = requests.get(URL, timeout=60)
response.raise_for_status()

data = response.json()
snapshot_time = datetime.now(timezone.utc)
timestamp = snapshot_time.strftime("%Y%m%d_%H%M%S")

# Zachowujemy oryginalną odpowiedź API
raw_path = RAW_DIR / f"bikepoints_{timestamp}.json"
with open(raw_path, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

records = []

for station in data:
    props = {
        item["key"]: item.get("value")
        for item in station.get("additionalProperties", [])
    }

    records.append({
        "station_id": station.get("id"),
        "station_name": station.get("commonName"),
        "latitude": station.get("lat"),
        "longitude": station.get("lon"),
        "bikes_available": props.get("NbBikes"),
        "empty_docks": props.get("NbEmptyDocks"),
        "total_docks": props.get("NbDocks"),
        "standard_bikes": props.get("NbStandardBikes"),
        "electric_bikes": props.get("NbEBikes"),
        "installed": props.get("Installed"),
        "locked": props.get("Locked"),
        "snapshot_utc": snapshot_time.isoformat()
    })

df = pd.DataFrame(records)

numeric_cols = [
    "latitude", "longitude", "bikes_available",
    "empty_docks", "total_docks",
    "standard_bikes", "electric_bikes"
]

for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Kontrole jakości danych
print("Liczba stacji:", len(df))
print("Duplikaty ID:", df["station_id"].duplicated().sum())
print("\nBraki danych:")
print(df.isna().sum())

invalid = (
    (df["bikes_available"] < 0) |
    (df["empty_docks"] < 0) |
    (df["total_docks"] <= 0) |
    (df["bikes_available"] > df["total_docks"])
)

print("Rekordy wymagające weryfikacji:", invalid.sum())

output = PROCESSED_DIR / f"bikepoints_{timestamp}.csv"
df.to_csv(output, index=False, encoding="utf-8-sig")

print("\nZapisano:", output)
print(df.head(10).to_string(index=False))
