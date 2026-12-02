
from pathlib import Path
from datetime import timezone
import pandas as pd
import pyodbc

BASE = Path(r"E:\Projekty\LondonBikeAnalytics")
CSV_PATH = BASE / "data" / "processed" / "station_metrics.csv"

SERVER = r"MATIZ\MATI"
DATABASE = "LondonBikeAnalytics"

# Połączenie z SQL Server
connection_string = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    f"SERVER={SERVER};"
    f"DATABASE={DATABASE};"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)

df = pd.read_csv(CSV_PATH)

required = [
    "station_id", "station_name", "latitude",
    "longitude", "snapshot_utc", "bikes_available",
    "empty_docks", "total_docks", "standard_bikes",
    "electric_bikes", "bike_availability_pct",
    "capacity_difference", "station_status"
]

missing = set(required) - set(df.columns)
if missing:
    raise ValueError(f"Brak kolumn: {missing}")

# Konwersja typów
df["snapshot_utc"] = (
    pd.to_datetime(df["snapshot_utc"], utc=True)
    .dt.tz_localize(None)
    .dt.floor("s")
)

if df[["station_id", "snapshot_utc"]].isna().any().any():
    raise ValueError("Brak klucza stacji lub czasu pomiaru")

if df.duplicated(["station_id", "snapshot_utc"]).any():
    raise ValueError("Zduplikowane pomiary w pliku")

def sql_value(value):
    if pd.isna(value):
        return None
    if hasattr(value, "to_pydatetime"):
        return value.to_pydatetime()
    if hasattr(value, "item"):
        return value.item()
    return value

station_sql = """
IF NOT EXISTS (
    SELECT 1 FROM dbo.DimStation
    WHERE station_id = ?
)
INSERT INTO dbo.DimStation
    (station_id, station_name, latitude, longitude)
VALUES (?, ?, ?, ?)
"""

snapshot_sql = """
IF NOT EXISTS (
    SELECT 1
    FROM dbo.FactStationSnapshot
    WHERE station_id = ? AND snapshot_utc = ?
)
INSERT INTO dbo.FactStationSnapshot (
    station_id, snapshot_utc, bikes_available,
    empty_docks, total_docks, standard_bikes,
    electric_bikes, bike_availability_pct,
    capacity_difference, station_status
)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
"""

conn = pyodbc.connect(connection_string)
conn.autocommit = False

try:
    cursor = conn.cursor()

    for row in df.itertuples(index=False):
        cursor.execute(
            station_sql,
            sql_value(row.station_id),
            sql_value(row.station_id),
            sql_value(row.station_name),
            sql_value(row.latitude),
            sql_value(row.longitude)
        )

        cursor.execute(
            snapshot_sql,
            sql_value(row.station_id),
            sql_value(row.snapshot_utc),
            sql_value(row.station_id),
            sql_value(row.snapshot_utc),
            sql_value(row.bikes_available),
            sql_value(row.empty_docks),
            sql_value(row.total_docks),
            sql_value(row.standard_bikes),
            sql_value(row.electric_bikes),
            sql_value(row.bike_availability_pct),
            sql_value(row.capacity_difference),
            sql_value(row.station_status)
        )

    conn.commit()
    print("Import zakończony poprawnie!")

    cursor.execute("SELECT COUNT(*) FROM dbo.DimStation")
    print("DimStation:", cursor.fetchone()[0])

    cursor.execute(
        "SELECT COUNT(*) FROM dbo.FactStationSnapshot"
    )
    print("FactStationSnapshot:", cursor.fetchone()[0])

except Exception:
    conn.rollback()
    raise
finally:
    conn.close()
