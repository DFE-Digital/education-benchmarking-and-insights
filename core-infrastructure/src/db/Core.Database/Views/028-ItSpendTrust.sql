DROP VIEW IF EXISTS VW_ItSpendTrustDefaultActual;
GO

CREATE VIEW VW_ItSpendTrustDefaultActual AS
SELECT
    b.RunId,
    b.CompanyNumber,
    t.TrustName,
    b.Year,
    MAX(CASE WHEN b.Category = 'Administration software and systems' THEN b.Value END) AS AdministrationSoftwareAndSystems,
    MAX(CASE WHEN b.Category = 'Connectivity' THEN b.Value END) AS Connectivity,
    MAX(CASE WHEN b.Category = 'IT Learning resources' THEN b.Value END) AS ItLearningResources,
    MAX(CASE WHEN b.Category = 'IT support and training' THEN b.Value END) AS ItSupport,
    MAX(CASE WHEN b.Category = 'Laptops, desktops and tablets' THEN b.Value END) AS LaptopsDesktopsAndTablets,
    MAX(CASE WHEN b.Category = 'Onsite servers' THEN b.Value END) AS OnsiteServers,
    MAX(CASE WHEN b.Category = 'Other hardware' THEN b.Value END) AS OtherHardware
FROM dbo.BudgetForecastReturn b
INNER JOIN dbo.Trust t
    ON b.CompanyNumber = t.CompanyNumber
WHERE b.RunType = N'default'
GROUP BY
    b.RunId,
    b.CompanyNumber,
    t.TrustName,
    b.Year;
GO

DROP VIEW IF EXISTS VW_ItSpendTrustCurrentAllYearsActual;
GO

CREATE VIEW VW_ItSpendTrustCurrentAllYearsActual AS
SELECT
    b.CompanyNumber,
    t.TrustName,
    b.Year,
    MAX(CASE WHEN b.Category = 'Administration software and systems' THEN b.Value END) AS AdministrationSoftwareAndSystems,
    MAX(CASE WHEN b.Category = 'Connectivity' THEN b.Value END) AS Connectivity,
    MAX(CASE WHEN b.Category = 'IT Learning resources' THEN b.Value END) AS ItLearningResources,
    MAX(CASE WHEN b.Category = 'IT support and training' THEN b.Value END) AS ItSupport,
    MAX(CASE WHEN b.Category = 'Laptops, desktops and tablets' THEN b.Value END) AS LaptopsDesktopsAndTablets,
    MAX(CASE WHEN b.Category = 'Onsite servers' THEN b.Value END) AS OnsiteServers,
    MAX(CASE WHEN b.Category = 'Other hardware' THEN b.Value END) AS OtherHardware
FROM dbo.BudgetForecastReturn b
INNER JOIN dbo.Trust t
    ON b.CompanyNumber = t.CompanyNumber
INNER JOIN dbo.Parameters pYear
    ON pYear.Name = N'CurrentYear'
   AND b.RunId = pYear.Value
INNER JOIN dbo.Parameters pBfr
    ON pBfr.Name = N'LatestBFRYear'
WHERE b.RunType = N'default'
  AND b.Year BETWEEN CAST(pBfr.Value AS INT) - 1 AND CAST(pBfr.Value AS INT) + 1
GROUP BY
    b.CompanyNumber,
    t.TrustName,
    b.Year;
GO

DROP VIEW IF EXISTS VW_ItSpendTrustCurrentPreviousYearActual;
GO

CREATE VIEW VW_ItSpendTrustCurrentPreviousYearActual AS
SELECT
    b.CompanyNumber,
    t.TrustName,
    MAX(CASE WHEN b.Category = 'Administration software and systems' THEN b.Value END) AS AdministrationSoftwareAndSystems,
    MAX(CASE WHEN b.Category = 'Connectivity' THEN b.Value END) AS Connectivity,
    MAX(CASE WHEN b.Category = 'IT Learning resources' THEN b.Value END) AS ItLearningResources,
    MAX(CASE WHEN b.Category = 'IT support and training' THEN b.Value END) AS ItSupport,
    MAX(CASE WHEN b.Category = 'Laptops, desktops and tablets' THEN b.Value END) AS LaptopsDesktopsAndTablets,
    MAX(CASE WHEN b.Category = 'Onsite servers' THEN b.Value END) AS OnsiteServers,
    MAX(CASE WHEN b.Category = 'Other hardware' THEN b.Value END) AS OtherHardware
FROM dbo.BudgetForecastReturn b
INNER JOIN dbo.Trust t
    ON b.CompanyNumber = t.CompanyNumber
INNER JOIN dbo.Parameters pYear
    ON pYear.Name = N'CurrentYear'
   AND b.RunId = pYear.Value
INNER JOIN dbo.Parameters pBfr
    ON pBfr.Name = N'LatestBFRYear'
WHERE b.RunType = N'default'
  AND b.Year = CAST(pBfr.Value AS INT) - 1
GROUP BY
    b.CompanyNumber,
    t.TrustName;
GO
