DROP VIEW IF EXISTS VW_ItSpendSchoolActual
    GO

CREATE VIEW VW_ItSpendSchoolActual AS
SELECT  RunId,
        RunType,
        URN,
        TotalPupils,
        PeriodCoveredByReturn,
        ConnectivityCosts                       AS Connectivity,
        OnsiteServersCosts                      AS OnsiteServers,
        ItLearningResourcesCosts                AS ItLearningResources,
        AdministrationSoftwareAndSystemsCosts   AS AdministrationSoftwareAndSystems,
        LaptopsDesktopsAndTabletsCosts          AS LaptopsDesktopsAndTablets,
        OtherHardwareCosts                      AS OtherHardware,
        ItSupportCosts                          AS ItSupport
FROM Financial
    GO

DROP VIEW IF EXISTS VW_ItSpendSchoolPercentExpenditure
    GO

CREATE VIEW VW_ItSpendSchoolPercentExpenditure AS
SELECT  RunId,
        RunType,
        URN,
        TotalPupils,
        PeriodCoveredByReturn,
        IIF(TotalExpenditure > 0.0, (ConnectivityCosts / TotalExpenditure) * 100, NULL)                     AS Connectivity,
        IIF(TotalExpenditure > 0.0, (OnsiteServersCosts / TotalExpenditure) * 100, NULL)                    AS OnsiteServers,
        IIF(TotalExpenditure > 0.0, (ItLearningResourcesCosts / TotalExpenditure) * 100, NULL)              AS ItLearningResources,
        IIF(TotalExpenditure > 0.0, (AdministrationSoftwareAndSystemsCosts / TotalExpenditure) * 100, NULL) AS AdministrationSoftwareAndSystems,
        IIF(TotalExpenditure > 0.0, (LaptopsDesktopsAndTabletsCosts / TotalExpenditure) * 100, NULL)        AS LaptopsDesktopsAndTablets,
        IIF(TotalExpenditure > 0.0, (OtherHardwareCosts / TotalExpenditure) * 100, NULL)                    AS OtherHardware,
        IIF(TotalExpenditure > 0.0, (ItSupportCosts / TotalExpenditure) * 100, NULL)                        AS ItSupport
FROM Financial
    GO

DROP VIEW IF EXISTS VW_ItSpendSchoolPercentIncome
    GO

CREATE VIEW VW_ItSpendSchoolPercentIncome AS
SELECT  RunId,
        RunType,
        URN,
        TotalPupils,
        PeriodCoveredByReturn,
        IIF(TotalIncome > 0.0, (ConnectivityCosts / TotalIncome) * 100, NULL)                       AS Connectivity,
        IIF(TotalIncome > 0.0, (OnsiteServersCosts / TotalIncome) * 100, NULL)                      AS OnsiteServers,
        IIF(TotalIncome > 0.0, (ItLearningResourcesCosts / TotalIncome) * 100, NULL)                AS ItLearningResources,
        IIF(TotalIncome > 0.0, (AdministrationSoftwareAndSystemsCosts / TotalIncome) * 100, NULL)   AS AdministrationSoftwareAndSystems,
        IIF(TotalIncome > 0.0, (LaptopsDesktopsAndTabletsCosts / TotalIncome) * 100, NULL)          AS LaptopsDesktopsAndTablets,
        IIF(TotalIncome > 0.0, (OtherHardwareCosts / TotalIncome) * 100, NULL)                      AS OtherHardware,
        IIF(TotalIncome > 0.0, (ItSupportCosts / TotalIncome) * 100, NULL)                          AS ItSupport
FROM Financial
    GO

DROP VIEW IF EXISTS VW_ItSpendSchoolPerUnit
    GO

CREATE VIEW VW_ItSpendSchoolPerUnit AS
SELECT  RunId,
        RunType,
        URN,
        TotalPupils,
        PeriodCoveredByReturn,
        IIF(TotalPupils > 0.0, ConnectivityCosts / TotalPupils, NULL)                       AS Connectivity,
        IIF(TotalPupils > 0.0, OnsiteServersCosts / TotalPupils, NULL)                      AS OnsiteServers,
        IIF(TotalPupils > 0.0, ItLearningResourcesCosts / TotalPupils, NULL)                AS ItLearningResources,
        IIF(TotalPupils > 0.0, AdministrationSoftwareAndSystemsCosts / TotalPupils, NULL)   AS AdministrationSoftwareAndSystems,
        IIF(TotalPupils > 0.0, LaptopsDesktopsAndTabletsCosts / TotalPupils, NULL)          AS LaptopsDesktopsAndTablets,
        IIF(TotalPupils > 0.0, OtherHardwareCosts / TotalPupils, NULL)                      AS OtherHardware,
        IIF(TotalPupils > 0.0, ItSupportCosts / TotalPupils, NULL)                          AS ItSupport
FROM Financial
    GO

DROP VIEW IF EXISTS VW_ItSpendSchoolDefaultActual
    GO

CREATE VIEW VW_ItSpendSchoolDefaultActual AS
SELECT *
FROM VW_ItSpendSchoolActual
WHERE RunType = 'default'
    GO

DROP VIEW IF EXISTS VW_ItSpendSchoolDefaultPercentExpenditure
    GO

CREATE VIEW VW_ItSpendSchoolDefaultPercentExpenditure AS
SELECT *
FROM VW_ItSpendSchoolPercentExpenditure
WHERE RunType = 'default'
    GO

DROP VIEW IF EXISTS VW_ItSpendSchoolDefaultPercentIncome
    GO

CREATE VIEW VW_ItSpendSchoolDefaultPercentIncome AS
SELECT *
FROM VW_ItSpendSchoolPercentIncome
WHERE RunType = 'default'
    GO

DROP VIEW IF EXISTS VW_ItSpendSchoolDefaultPerUnit
    GO

CREATE VIEW VW_ItSpendSchoolDefaultPerUnit AS
SELECT *
FROM VW_ItSpendSchoolPerUnit
WHERE RunType = 'default'
    GO

DROP VIEW IF EXISTS VW_ItSpendSchoolDefaultCurrentActual
    GO

CREATE VIEW VW_ItSpendSchoolDefaultCurrentActual AS
SELECT f.RunId,
       f.RunType,
       f.URN,
       f.TotalPupils,
       f.PeriodCoveredByReturn,
       f.ConnectivityCosts                     AS Connectivity,
       f.OnsiteServersCosts                    AS OnsiteServers,
       f.ItLearningResourcesCosts              AS ItLearningResources,
       f.AdministrationSoftwareAndSystemsCosts AS AdministrationSoftwareAndSystems,
       f.LaptopsDesktopsAndTabletsCosts        AS LaptopsDesktopsAndTablets,
       f.OtherHardwareCosts                    AS OtherHardware,
       f.ItSupportCosts                        AS ItSupport,
       s.SchoolName,
       s.SchoolType,
       s.LAName
FROM dbo.Financial f
INNER JOIN dbo.School s ON s.URN = f.URN
INNER JOIN dbo.Parameters p ON p.Name = N'CurrentYear' AND f.RunId = p.Value
WHERE f.RunType = N'default'
    GO

DROP VIEW IF EXISTS VW_ItSpendSchoolDefaultCurrentPercentExpenditure
    GO

CREATE VIEW VW_ItSpendSchoolDefaultCurrentPercentExpenditure AS
SELECT f.RunId,
       f.RunType,
       f.URN,
       f.TotalPupils,
       f.PeriodCoveredByReturn,
       (f.ConnectivityCosts / d.Exp) * 100                     AS Connectivity,
       (f.OnsiteServersCosts / d.Exp) * 100                    AS OnsiteServers,
       (f.ItLearningResourcesCosts / d.Exp) * 100              AS ItLearningResources,
       (f.AdministrationSoftwareAndSystemsCosts / d.Exp) * 100 AS AdministrationSoftwareAndSystems,
       (f.LaptopsDesktopsAndTabletsCosts / d.Exp) * 100        AS LaptopsDesktopsAndTablets,
       (f.OtherHardwareCosts / d.Exp) * 100                    AS OtherHardware,
       (f.ItSupportCosts / d.Exp) * 100                        AS ItSupport,
       s.SchoolName,
       s.SchoolType,
       s.LAName
FROM dbo.Financial f
INNER JOIN dbo.School s ON s.URN = f.URN
INNER JOIN dbo.Parameters p ON p.Name = N'CurrentYear' AND f.RunId = p.Value
CROSS APPLY (SELECT CASE WHEN f.TotalExpenditure > 0.0 THEN f.TotalExpenditure END AS Exp) d
WHERE f.RunType = N'default'
    GO

DROP VIEW IF EXISTS VW_ItSpendSchoolDefaultCurrentPercentIncome
    GO

CREATE VIEW VW_ItSpendSchoolDefaultCurrentPercentIncome AS
SELECT f.RunId,
       f.RunType,
       f.URN,
       f.TotalPupils,
       f.PeriodCoveredByReturn,
       (f.ConnectivityCosts / d.Inc) * 100                     AS Connectivity,
       (f.OnsiteServersCosts / d.Inc) * 100                    AS OnsiteServers,
       (f.ItLearningResourcesCosts / d.Inc) * 100              AS ItLearningResources,
       (f.AdministrationSoftwareAndSystemsCosts / d.Inc) * 100 AS AdministrationSoftwareAndSystems,
       (f.LaptopsDesktopsAndTabletsCosts / d.Inc) * 100        AS LaptopsDesktopsAndTablets,
       (f.OtherHardwareCosts / d.Inc) * 100                    AS OtherHardware,
       (f.ItSupportCosts / d.Inc) * 100                        AS ItSupport,
       s.SchoolName,
       s.SchoolType,
       s.LAName
FROM dbo.Financial f
INNER JOIN dbo.School s ON s.URN = f.URN
INNER JOIN dbo.Parameters p ON p.Name = N'CurrentYear' AND f.RunId = p.Value
CROSS APPLY (SELECT CASE WHEN f.TotalIncome > 0.0 THEN f.TotalIncome END AS Inc) d
WHERE f.RunType = N'default'
    GO

DROP VIEW IF EXISTS VW_ItSpendSchoolDefaultCurrentPerUnit
    GO

CREATE VIEW VW_ItSpendSchoolDefaultCurrentPerUnit AS
SELECT f.RunId,
       f.RunType,
       f.URN,
       f.TotalPupils,
       f.PeriodCoveredByReturn,
       f.ConnectivityCosts / d.Pupils                     AS Connectivity,
       f.OnsiteServersCosts / d.Pupils                    AS OnsiteServers,
       f.ItLearningResourcesCosts / d.Pupils              AS ItLearningResources,
       f.AdministrationSoftwareAndSystemsCosts / d.Pupils AS AdministrationSoftwareAndSystems,
       f.LaptopsDesktopsAndTabletsCosts / d.Pupils        AS LaptopsDesktopsAndTablets,
       f.OtherHardwareCosts / d.Pupils                    AS OtherHardware,
       f.ItSupportCosts / d.Pupils                        AS ItSupport,
       s.SchoolName,
       s.SchoolType,
       s.LAName
FROM dbo.Financial f
INNER JOIN dbo.School s ON s.URN = f.URN
INNER JOIN dbo.Parameters p ON p.Name = N'CurrentYear' AND f.RunId = p.Value
CROSS APPLY (SELECT CASE WHEN f.TotalPupils > 0.0 THEN f.TotalPupils END AS Pupils) d
WHERE f.RunType = N'default'
    GO
