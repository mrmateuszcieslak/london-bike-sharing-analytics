USE LondonBikeAnalytics;
GO

CREATE TABLE dbo.DimStation (
    station_id NVARCHAR(100) NOT NULL PRIMARY KEY,
    station_name NVARCHAR(255) NOT NULL,
    latitude FLOAT NULL,
    longitude FLOAT NULL
);
GO
CREATE TABLE dbo.FactStationSnapshot (
    snapshot_id BIGINT IDENTITY(1,1) PRIMARY KEY,
    station_id NVARCHAR(100) NOT NULL,
    snapshot_utc DATETIME2(0) NOT NULL,
    bikes_available INT NULL,
    empty_docks INT NULL,
    total_docks INT NULL,
    standard_bikes INT NULL,
    electric_bikes INT NULL,
    bike_availability_pct FLOAT NULL,
    capacity_difference INT NULL,
    station_status VARCHAR(30) NULL,

    CONSTRAINT FK_FactStationSnapshot_DimStation
        FOREIGN KEY (station_id)
        REFERENCES dbo.DimStation(station_id),

    CONSTRAINT UQ_StationSnapshot
        UNIQUE (station_id, snapshot_utc)
);
GO

CREATE INDEX IX_FactStationSnapshot_Time
ON dbo.FactStationSnapshot(snapshot_utc);
GO