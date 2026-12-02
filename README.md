
# 🚲 London Bike Sharing Analytics

![Power BI](https://img.shields.io/badge/Power%20BI-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQL Server](https://img.shields.io/badge/SQL%20Server-CC2927?style=for-the-badge)
![DAX](https://img.shields.io/badge/DAX-0078D4?style=for-the-badge)

## Project Overview

An end-to-end Business Intelligence project analysing London's
bike-sharing network using real-world data from Transport
for London (TfL).

The project covers data extraction, ETL, SQL Server,
data quality validation, dimensional modelling and
interactive Power BI reporting.

## Architecture

```mermaid
flowchart LR
    A[TfL API] --> B[Python ETL]
    B --> C[SQL Server]
    C --> D[Data Quality]
    C --> E[Power BI]
```

## Dashboard

A seven-page interactive Power BI report:

- Table of Contents
- Network Overview
- Station Map
- Bike Availability
- Station Performance
- Station Explorer
- Key Insights

## Key Metrics

| Metric | Value |
|---|---:|
| Total Stations | 798 |
| Available Bikes | 7,903 |
| Total Dock Capacity | 20,977 |
| Empty Stations | 97 |
| Full Stations | 50 |
| Bike Availability | 37.67% |
| Electric Bikes Share | 10.59% |
| Low Availability Stations | 23.43% |

## Data Quality

Nine SQL validation checks covering completeness,
uniqueness, referential integrity, numeric validity
and data consistency.

| Result | Count |
|---|---:|
| PASS | 8 |
| WARNING | 1 |
| FAIL | 0 |

Capacity discrepancies were identified in 686 station
snapshots, with a net difference of 1,806 docks (8.61%).

The affected records were retained for further investigation.

## Business Insights

- Uneven bicycle availability across the network.
- Nearly one-quarter of stations have availability below 10%.
- Bicycle redistribution and capacity discrepancies
  require further investigation.

## Repository Structure

```text
LondonBikeAnalytics/
├── data/
├── powerbi/
├── reports/
├── sql/
├── src/
├── tests/
├── requirements.txt
└── README.md
```

## Limitations

Single-snapshot analysis with manual refresh.
Historical trends and automated refresh are outside
the current project scope.

## Data Source

[Transport for London – BikePoint API](https://api.tfl.gov.uk/BikePoint)

## Author

**Mateusz Cieślak**

[GitHub](https://github.com/mrmateuszcieslak) |
[LinkedIn](https://www.linkedin.com/in/mateuszcieslak1/)
