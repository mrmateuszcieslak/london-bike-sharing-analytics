--DQQ1--
USE LondonBikeAnalytics;
GO

SELECT
    'DimStation' AS TableName,
    COUNT(*) AS RecordCount
FROM dbo.DimStation

UNION ALL

SELECT
    'FactStationSnapshot',
    COUNT(*)
FROM dbo.FactStationSnapshot;
 --=============================================
 --DQ02: Uniqueness Check
 --=============================================

 Duplicate station identifiers
SELECT
    station_id,
    COUNT(*) AS DuplicateCount
FROM dbo.DimStation
GROUP BY station_id
HAVING COUNT(*) > 1;

-- Duplicate station snapshots
SELECT
    station_id,
    snapshot_utc,
    COUNT(*) AS DuplicateCount
FROM dbo.FactStationSnapshot
GROUP BY
    station_id,
    snapshot_utc
HAVING COUNT(*) > 1;
 --=============================================
 --DQ03: Completeness Check
 --=============================================

-- Missing station attributes
SELECT *
FROM dbo.DimStation
WHERE station_id IS NULL
   OR station_name IS NULL
   OR LTRIM(RTRIM(station_name)) = ''
   OR latitude IS NULL
   OR longitude IS NULL;

-- Missing snapshot attributes
SELECT *
FROM dbo.FactStationSnapshot
WHERE snapshot_id IS NULL
   OR station_id IS NULL
   OR snapshot_utc IS NULL
   OR bikes_available IS NULL
   OR empty_docks IS NULL
   OR total_docks IS NULL
   OR standard_bikes IS NULL
   OR electric_bikes IS NULL
   OR bike_availability_pct IS NULL
   OR capacity_difference IS NULL
   OR station_status IS NULL
   OR LTRIM(RTRIM(station_status)) = '';
-- =============================================
-- DQ04: Referential Integrity
-- =============================================

SELECT f.*
FROM dbo.FactStationSnapshot AS f
LEFT JOIN dbo.DimStation AS d
    ON f.station_id = d.station_id
WHERE d.station_id IS NULL;

-- =============================================
-- DQ05: Numeric Validity
-- =============================================
SELECT *
FROM dbo.FactStationSnapshot
WHERE bikes_available < 0
   OR empty_docks < 0
   OR total_docks <= 0
   OR standard_bikes < 0
   OR electric_bikes < 0
   OR bikes_available > total_docks
   OR empty_docks > total_docks;
-- =============================================
-- DQ06: Geographic Validation
-- =============================================

-- Global coordinate validation
SELECT *
FROM dbo.DimStation
WHERE latitude NOT BETWEEN -90 AND 90
   OR longitude NOT BETWEEN -180 AND 180;

-- London geographic area validation
SELECT *
FROM dbo.DimStation
WHERE latitude NOT BETWEEN 51.2 AND 51.8
   OR longitude NOT BETWEEN -0.6 AND 0.4;

-- =============================================
-- DQ07: Capacity Consistency
-- =============================================

-- Detailed capacity discrepancies

SELECT
    d.station_id,
    d.station_name,
    f.total_docks,
    f.bikes_available,
    f.empty_docks,
    f.total_docks
        - f.bikes_available
        - f.empty_docks AS CapacityDifference
FROM dbo.FactStationSnapshot AS f
INNER JOIN dbo.DimStation AS d
    ON f.station_id = d.station_id
WHERE f.total_docks <>
      f.bikes_available + f.empty_docks
ORDER BY ABS(
    f.total_docks
    - f.bikes_available
    - f.empty_docks
) DESC;


-- Capacity discrepancy summary

SELECT
    COUNT(*) AS TotalSnapshots,

    SUM(CASE
        WHEN total_docks <> bikes_available + empty_docks
        THEN 1 ELSE 0
    END) AS SnapshotsWithDiscrepancy,

    SUM(CASE
        WHEN total_docks = bikes_available + empty_docks
        THEN 1 ELSE 0
    END) AS SnapshotsWithoutDiscrepancy,

    SUM(total_docks) AS TotalDockCapacity,

    SUM(bikes_available) AS AvailableBikes,

    SUM(empty_docks) AS EmptyDocks,

    SUM(
        total_docks - bikes_available - empty_docks
    ) AS NetCapacityDifference,

    SUM(ABS(
        total_docks - bikes_available - empty_docks
    )) AS AbsoluteCapacityDifference,

    CAST(
        100.0 * SUM(
            total_docks - bikes_available - empty_docks
        ) / NULLIF(SUM(total_docks), 0)
        AS DECIMAL(10,2)
    ) AS NetDiscrepancyPct,

    CAST(
        100.0 * SUM(CASE
            WHEN total_docks <> bikes_available + empty_docks
            THEN 1 ELSE 0
        END) / NULLIF(COUNT(*), 0)
        AS DECIMAL(10,2)
    ) AS AffectedSnapshotsPct

FROM dbo.FactStationSnapshot;

-- =============================================
-- DQ08: Bike Type Consistency
-- =============================================

SELECT
    station_id,
    snapshot_utc,
    bikes_available,
    standard_bikes,
    electric_bikes,
    bikes_available
        - standard_bikes
        - electric_bikes AS BikeTypeDifference
FROM dbo.FactStationSnapshot
WHERE bikes_available <>
      standard_bikes + electric_bikes;