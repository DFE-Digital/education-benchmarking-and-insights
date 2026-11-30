DROP VIEW IF EXISTS VW_ItSpendTrustDefaultActual;
GO

CREATE VIEW VW_ItSpendTrustDefaultActual AS
SELECT
    b.RunId,
    b.CompanyNumber,
    t.TrustName,
    b.Year,
    b.AdministrationSoftwareAndSystems,
    b.Connectivity,
    b.ItLearningResources,
    b.ItSupport,
    b.LaptopsDesktopsAndTablets,
    b.OnsiteServers,
    b.OtherHardware
FROM (
    SELECT
        RunId,
        CompanyNumber,
        Year,
        MAX(CASE WHEN Category = 'Administration software and systems' THEN Value END) AS AdministrationSoftwareAndSystems,
        MAX(CASE WHEN Category = 'Connectivity' THEN Value END) AS Connectivity,
        MAX(CASE WHEN Category = 'IT Learning resources' THEN Value END) AS ItLearningResources,
        MAX(CASE WHEN Category = 'IT support and training' THEN Value END) AS ItSupport,
        MAX(CASE WHEN Category = 'Laptops, desktops and tablets' THEN Value END) AS LaptopsDesktopsAndTablets,
        MAX(CASE WHEN Category = 'Onsite servers' THEN Value END) AS OnsiteServers,
        MAX(CASE WHEN Category = 'Other hardware' THEN Value END) AS OtherHardware
    FROM BudgetForecastReturn
    WHERE RunType = 'default'
    GROUP BY
        RunId,
        CompanyNumber,
        Year
) b
INNER JOIN Trust t
    ON b.CompanyNumber = t.CompanyNumber;
GO

DROP VIEW IF EXISTS VW_ItSpendTrustCurrentAllYearsActual;
GO

CREATE VIEW VW_ItSpendTrustCurrentAllYearsActual AS
SELECT
    b.CompanyNumber,
    t.TrustName,
    b.Year,
    b.AdministrationSoftwareAndSystems,
    b.Connectivity,
    b.ItLearningResources,
    b.ItSupport,
    b.LaptopsDesktopsAndTablets,
    b.OnsiteServers,
    b.OtherHardware
FROM (
    SELECT
        bfr.CompanyNumber,
        bfr.Year,
        MAX(CASE WHEN bfr.Category = 'Administration software and systems' THEN bfr.Value END) AS AdministrationSoftwareAndSystems,
        MAX(CASE WHEN bfr.Category = 'Connectivity' THEN bfr.Value END) AS Connectivity,
        MAX(CASE WHEN bfr.Category = 'IT Learning resources' THEN bfr.Value END) AS ItLearningResources,
        MAX(CASE WHEN bfr.Category = 'IT support and training' THEN bfr.Value END) AS ItSupport,
        MAX(CASE WHEN bfr.Category = 'Laptops, desktops and tablets' THEN bfr.Value END) AS LaptopsDesktopsAndTablets,
        MAX(CASE WHEN bfr.Category = 'Onsite servers' THEN bfr.Value END) AS OnsiteServers,
        MAX(CASE WHEN bfr.Category = 'Other hardware' THEN bfr.Value END) AS OtherHardware
    FROM BudgetForecastReturn bfr
    INNER JOIN Parameters cy ON cy.Name = 'CurrentYear' AND bfr.RunId = cy.Value
    INNER JOIN Parameters byr ON byr.Name = 'LatestBFRYear'
    WHERE bfr.RunType = 'default'
      AND bfr.Year BETWEEN CAST(byr.Value AS INT) - 1 AND CAST(byr.Value AS INT) + 1
    GROUP BY
        bfr.CompanyNumber,
        bfr.Year
) b
INNER JOIN Trust t
    ON b.CompanyNumber = t.CompanyNumber;
GO

DROP VIEW IF EXISTS VW_ItSpendTrustCurrentPreviousYearActual;
GO

CREATE VIEW VW_ItSpendTrustCurrentPreviousYearActual AS
SELECT
    b.CompanyNumber,
    t.TrustName,
    b.AdministrationSoftwareAndSystems,
    b.Connectivity,
    b.ItLearningResources,
    b.ItSupport,
    b.LaptopsDesktopsAndTablets,
    b.OnsiteServers,
    b.OtherHardware
FROM (
    SELECT
        bfr.CompanyNumber,
        MAX(CASE WHEN bfr.Category = 'Administration software and systems' THEN bfr.Value END) AS AdministrationSoftwareAndSystems,
        MAX(CASE WHEN bfr.Category = 'Connectivity' THEN bfr.Value END) AS Connectivity,
        MAX(CASE WHEN bfr.Category = 'IT Learning resources' THEN bfr.Value END) AS ItLearningResources,
        MAX(CASE WHEN bfr.Category = 'IT support and training' THEN bfr.Value END) AS ItSupport,
        MAX(CASE WHEN bfr.Category = 'Laptops, desktops and tablets' THEN bfr.Value END) AS LaptopsDesktopsAndTablets,
        MAX(CASE WHEN bfr.Category = 'Onsite servers' THEN bfr.Value END) AS OnsiteServers,
        MAX(CASE WHEN bfr.Category = 'Other hardware' THEN bfr.Value END) AS OtherHardware
    FROM BudgetForecastReturn bfr
    INNER JOIN Parameters cy ON cy.Name = 'CurrentYear' AND bfr.RunId = cy.Value
    INNER JOIN Parameters byr ON byr.Name = 'LatestBFRYear' AND bfr.Year = CAST(byr.Value AS INT) - 1
    WHERE bfr.RunType = 'default'
    GROUP BY
        bfr.CompanyNumber
) b
INNER JOIN Trust t
    ON b.CompanyNumber = t.CompanyNumber
GO
