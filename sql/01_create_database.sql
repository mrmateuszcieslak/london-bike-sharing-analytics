IF DB_ID(N'LondonBikeAnalytics') IS NULL
BEGIN
    CREATE DATABASE LondonBikeAnalytics;
END;
GO

USE LondonBikeAnalytics;
GO

SELECT DB_NAME() AS CurrentDatabase;
