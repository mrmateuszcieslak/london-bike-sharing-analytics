
USE LondonBikeAnalytics;
GO

-- 1. Sprawdzenie istniej¹cych tabel
SELECT
    TABLE_SCHEMA,
    TABLE_NAME
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_TYPE = 'BASE TABLE'
ORDER BY TABLE_NAME;
GO

-- 2. Sprawdzenie liczby rekordów
SELECT
    'DimStation' AS TableName,
    COUNT(*) AS [RowCount]
FROM dbo.DimStation

UNION ALL

SELECT
    'FactStationSnapshot' AS TableName,
    COUNT(*) AS [RowCount]
FROM dbo.FactStationSnapshot;
GO


