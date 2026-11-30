DROP VIEW IF EXISTS VW_ItSpendSchoolActual
GO

CREATE VIEW VW_ItSpendSchoolActual AS
SELECT RunId,
       RunType,
       URN,
       TotalPupils,
       PeriodCoveredByReturn,
       ConnectivityCosts                     AS Connectivity,
       OnsiteServersCosts                    AS OnsiteServers,
       ItLearningResourcesCosts              AS ItLearningResources,
       AdministrationSoftwareAndSystemsCosts AS AdministrationSoftwareAndSystems,
       LaptopsDesktopsAndTabletsCosts        AS LaptopsDesktopsAndTablets,
       OtherHardwareCosts                    AS OtherHardware,
       ItSupportCosts                        AS ItSupport
FROM Financial
GO

DROP VIEW IF EXISTS VW_ItSpendSchoolPercentExpenditure
GO

CREATE VIEW VW_ItSpendSchoolPercentExpenditure AS
SELECT RunId,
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
SELECT RunId,
       RunType,
       URN,
       TotalPupils,
       PeriodCoveredByReturn,
       IIF(TotalIncome > 0.0, (ConnectivityCosts / TotalIncome) * 100, NULL)                     AS Connectivity,
       IIF(TotalIncome > 0.0, (OnsiteServersCosts / TotalIncome) * 100, NULL)                    AS OnsiteServers,
       IIF(TotalIncome > 0.0, (ItLearningResourcesCosts / TotalIncome) * 100, NULL)              AS ItLearningResources,
       IIF(TotalIncome > 0.0, (AdministrationSoftwareAndSystemsCosts / TotalIncome) * 100, NULL) AS AdministrationSoftwareAndSystems,
       IIF(TotalIncome > 0.0, (LaptopsDesktopsAndTabletsCosts / TotalIncome) * 100, NULL)        AS LaptopsDesktopsAndTablets,
       IIF(TotalIncome > 0.0, (OtherHardwareCosts / TotalIncome) * 100, NULL)                    AS OtherHardware,
       IIF(TotalIncome > 0.0, (ItSupportCosts / TotalIncome) * 100, NULL)                        AS ItSupport
FROM Financial
GO

DROP VIEW IF EXISTS VW_ItSpendSchoolPerUnit
GO

CREATE VIEW VW_ItSpendSchoolPerUnit AS
SELECT RunId,
       RunType,
       URN,
       TotalPupils,
       PeriodCoveredByReturn,
       IIF(TotalPupils > 0.0, ConnectivityCosts / TotalPupils, NULL)                     AS Connectivity,
       IIF(TotalPupils > 0.0, OnsiteServersCosts / TotalPupils, NULL)                    AS OnsiteServers,
       IIF(TotalPupils > 0.0, ItLearningResourcesCosts / TotalPupils, NULL)              AS ItLearningResources,
       IIF(TotalPupils > 0.0, AdministrationSoftwareAndSystemsCosts / TotalPupils, NULL) AS AdministrationSoftwareAndSystems,
       IIF(TotalPupils > 0.0, LaptopsDesktopsAndTabletsCosts / TotalPupils, NULL)        AS LaptopsDesktopsAndTablets,
       IIF(TotalPupils > 0.0, OtherHardwareCosts / TotalPupils, NULL)                    AS OtherHardware,
       IIF(TotalPupils > 0.0, ItSupportCosts / TotalPupils, NULL)                        AS ItSupport
FROM Financial
GO

DROP VIEW IF EXISTS VW_ItSpendSchoolDefaultActual
GO

CREATE VIEW VW_ItSpendSchoolDefaultActual AS
SELECT RunId,
       RunType,
       URN,
       TotalPupils,
       PeriodCoveredByReturn,
       ConnectivityCosts                     AS Connectivity,
       OnsiteServersCosts                    AS OnsiteServers,
       ItLearningResourcesCosts              AS ItLearningResources,
       AdministrationSoftwareAndSystemsCosts AS AdministrationSoftwareAndSystems,
       LaptopsDesktopsAndTabletsCosts        AS LaptopsDesktopsAndTablets,
       OtherHardwareCosts                    AS OtherHardware,
       ItSupportCosts                        AS ItSupport
FROM Financial
WHERE RunType = 'default'
GO

DROP VIEW IF EXISTS VW_ItSpendSchoolDefaultPercentExpenditure
GO

CREATE VIEW VW_ItSpendSchoolDefaultPercentExpenditure AS
SELECT RunId,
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
WHERE RunType = 'default'
GO

DROP VIEW IF EXISTS VW_ItSpendSchoolDefaultPercentIncome
GO

CREATE VIEW VW_ItSpendSchoolDefaultPercentIncome AS
SELECT RunId,
       RunType,
       URN,
       TotalPupils,
       PeriodCoveredByReturn,
       IIF(TotalIncome > 0.0, (ConnectivityCosts / TotalIncome) * 100, NULL)                     AS Connectivity,
       IIF(TotalIncome > 0.0, (OnsiteServersCosts / TotalIncome) * 100, NULL)                    AS OnsiteServers,
       IIF(TotalIncome > 0.0, (ItLearningResourcesCosts / TotalIncome) * 100, NULL)              AS ItLearningResources,
       IIF(TotalIncome > 0.0, (AdministrationSoftwareAndSystemsCosts / TotalIncome) * 100, NULL) AS AdministrationSoftwareAndSystems,
       IIF(TotalIncome > 0.0, (LaptopsDesktopsAndTabletsCosts / TotalIncome) * 100, NULL)        AS LaptopsDesktopsAndTablets,
       IIF(TotalIncome > 0.0, (OtherHardwareCosts / TotalIncome) * 100, NULL)                    AS OtherHardware,
       IIF(TotalIncome > 0.0, (ItSupportCosts / TotalIncome) * 100, NULL)                        AS ItSupport
FROM Financial
WHERE RunType = 'default'
GO

DROP VIEW IF EXISTS VW_ItSpendSchoolDefaultPerUnit
GO

CREATE VIEW VW_ItSpendSchoolDefaultPerUnit AS
SELECT RunId,
       RunType,
       URN,
       TotalPupils,
       PeriodCoveredByReturn,
       IIF(TotalPupils > 0.0, ConnectivityCosts / TotalPupils, NULL)                     AS Connectivity,
       IIF(TotalPupils > 0.0, OnsiteServersCosts / TotalPupils, NULL)                    AS OnsiteServers,
       IIF(TotalPupils > 0.0, ItLearningResourcesCosts / TotalPupils, NULL)              AS ItLearningResources,
       IIF(TotalPupils > 0.0, AdministrationSoftwareAndSystemsCosts / TotalPupils, NULL) AS AdministrationSoftwareAndSystems,
       IIF(TotalPupils > 0.0, LaptopsDesktopsAndTabletsCosts / TotalPupils, NULL)        AS LaptopsDesktopsAndTablets,
       IIF(TotalPupils > 0.0, OtherHardwareCosts / TotalPupils, NULL)                    AS OtherHardware,
       IIF(TotalPupils > 0.0, ItSupportCosts / TotalPupils, NULL)                        AS ItSupport
FROM Financial
WHERE RunType = 'default'
GO

DROP VIEW IF EXISTS VW_ItSpendSchoolDefaultCurrentActual
GO

CREATE VIEW VW_ItSpendSchoolDefaultCurrentActual AS
SELECT c.RunId,
       c.RunType,
       c.URN,
       c.TotalPupils,
       c.PeriodCoveredByReturn,
       c.ConnectivityCosts                     AS Connectivity,
       c.OnsiteServersCosts                    AS OnsiteServers,
       c.ItLearningResourcesCosts              AS ItLearningResources,
       c.AdministrationSoftwareAndSystemsCosts AS AdministrationSoftwareAndSystems,
       c.LaptopsDesktopsAndTabletsCosts        AS LaptopsDesktopsAndTablets,
       c.OtherHardwareCosts                    AS OtherHardware,
       c.ItSupportCosts                        AS ItSupport,
       s.SchoolName,
       s.SchoolType,
       s.LAName
FROM School s
         INNER JOIN Financial c ON c.URN = s.URN
WHERE c.RunType = 'default'
  AND c.RunId = (SELECT Value FROM Parameters WHERE Name = 'CurrentYear')
GO

DROP VIEW IF EXISTS VW_ItSpendSchoolDefaultCurrentPercentExpenditure
GO

CREATE VIEW VW_ItSpendSchoolDefaultCurrentPercentExpenditure AS
SELECT c.RunId,
       c.RunType,
       c.URN,
       c.TotalPupils,
       c.PeriodCoveredByReturn,
       IIF(c.TotalExpenditure > 0.0, (c.ConnectivityCosts / c.TotalExpenditure) * 100, NULL)                     AS Connectivity,
       IIF(c.TotalExpenditure > 0.0, (c.OnsiteServersCosts / c.TotalExpenditure) * 100, NULL)                    AS OnsiteServers,
       IIF(c.TotalExpenditure > 0.0, (c.ItLearningResourcesCosts / c.TotalExpenditure) * 100, NULL)              AS ItLearningResources,
       IIF(c.TotalExpenditure > 0.0, (c.AdministrationSoftwareAndSystemsCosts / c.TotalExpenditure) * 100, NULL) AS AdministrationSoftwareAndSystems,
       IIF(c.TotalExpenditure > 0.0, (c.LaptopsDesktopsAndTabletsCosts / c.TotalExpenditure) * 100, NULL)        AS LaptopsDesktopsAndTablets,
       IIF(c.TotalExpenditure > 0.0, (c.OtherHardwareCosts / c.TotalExpenditure) * 100, NULL)                    AS OtherHardware,
       IIF(c.TotalExpenditure > 0.0, (c.ItSupportCosts / c.TotalExpenditure) * 100, NULL)                        AS ItSupport,
       s.SchoolName,
       s.SchoolType,
       s.LAName
FROM School s
         INNER JOIN Financial c ON c.URN = s.URN
WHERE c.RunType = 'default'
  AND c.RunId = (SELECT Value FROM Parameters WHERE Name = 'CurrentYear')
GO

DROP VIEW IF EXISTS VW_ItSpendSchoolDefaultCurrentPercentIncome
GO

CREATE VIEW VW_ItSpendSchoolDefaultCurrentPercentIncome AS
SELECT c.RunId,
       c.RunType,
       c.URN,
       c.TotalPupils,
       c.PeriodCoveredByReturn,
       IIF(c.TotalIncome > 0.0, (c.ConnectivityCosts / c.TotalIncome) * 100, NULL)                     AS Connectivity,
       IIF(c.TotalIncome > 0.0, (c.OnsiteServersCosts / c.TotalIncome) * 100, NULL)                    AS OnsiteServers,
       IIF(c.TotalIncome > 0.0, (c.ItLearningResourcesCosts / c.TotalIncome) * 100, NULL)              AS ItLearningResources,
       IIF(c.TotalIncome > 0.0, (c.AdministrationSoftwareAndSystemsCosts / c.TotalIncome) * 100, NULL) AS AdministrationSoftwareAndSystems,
       IIF(c.TotalIncome > 0.0, (c.LaptopsDesktopsAndTabletsCosts / c.TotalIncome) * 100, NULL)        AS LaptopsDesktopsAndTablets,
       IIF(c.TotalIncome > 0.0, (c.OtherHardwareCosts / c.TotalIncome) * 100, NULL)                    AS OtherHardware,
       IIF(c.TotalIncome > 0.0, (c.ItSupportCosts / c.TotalIncome) * 100, NULL)                        AS ItSupport,
       s.SchoolName,
       s.SchoolType,
       s.LAName
FROM School s
         INNER JOIN Financial c ON c.URN = s.URN
WHERE c.RunType = 'default'
  AND c.RunId = (SELECT Value FROM Parameters WHERE Name = 'CurrentYear')
GO

DROP VIEW IF EXISTS VW_ItSpendSchoolDefaultCurrentPerUnit
GO

CREATE VIEW VW_ItSpendSchoolDefaultCurrentPerUnit AS
SELECT c.RunId,
       c.RunType,
       c.URN,
       c.TotalPupils,
       c.PeriodCoveredByReturn,
       IIF(c.TotalPupils > 0.0, c.ConnectivityCosts / c.TotalPupils, NULL)                     AS Connectivity,
       IIF(c.TotalPupils > 0.0, c.OnsiteServersCosts / c.TotalPupils, NULL)                    AS OnsiteServers,
       IIF(c.TotalPupils > 0.0, c.ItLearningResourcesCosts / c.TotalPupils, NULL)              AS ItLearningResources,
       IIF(c.TotalPupils > 0.0, c.AdministrationSoftwareAndSystemsCosts / c.TotalPupils, NULL) AS AdministrationSoftwareAndSystems,
       IIF(c.TotalPupils > 0.0, c.LaptopsDesktopsAndTabletsCosts / c.TotalPupils, NULL)        AS LaptopsDesktopsAndTablets,
       IIF(c.TotalPupils > 0.0, c.OtherHardwareCosts / c.TotalPupils, NULL)                    AS OtherHardware,
       IIF(c.TotalPupils > 0.0, c.ItSupportCosts / c.TotalPupils, NULL)                        AS ItSupport,
       s.SchoolName,
       s.SchoolType,
       s.LAName
FROM School s
         INNER JOIN Financial c ON c.URN = s.URN
WHERE c.RunType = 'default'
  AND c.RunId = (SELECT Value FROM Parameters WHERE Name = 'CurrentYear')
GO
