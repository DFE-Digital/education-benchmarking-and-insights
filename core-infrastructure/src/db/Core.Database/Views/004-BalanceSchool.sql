DROP VIEW IF EXISTS VW_BalanceSchoolDefaultCurrentActual
GO

CREATE VIEW VW_BalanceSchoolDefaultCurrentActual AS
SELECT s.URN,
       s.SchoolName,
       s.SchoolType,
       s.LAName,
       f.PeriodCoveredByReturn,
       f.InYearBalance,
       f.RevenueReserve
FROM School s
         INNER JOIN Financial f ON f.URN = s.URN
WHERE f.RunType = 'default'
  AND f.RunId = (SELECT Value FROM Parameters WHERE Name = 'CurrentYear')
GO

DROP VIEW IF EXISTS VW_BalanceSchoolDefaultActual
GO

CREATE VIEW VW_BalanceSchoolDefaultActual AS
SELECT RunId,
       URN,
       OverallPhase,
       FinanceType,
       InYearBalance,
       RevenueReserve
FROM Financial
WHERE RunType = 'default'
GO

DROP VIEW IF EXISTS VW_BalanceSchoolDefaultPercentExpenditure
GO

CREATE VIEW VW_BalanceSchoolDefaultPercentExpenditure AS
SELECT RunId,
       URN,
       OverallPhase,
       FinanceType,
       IIF(TotalExpenditure != 0, (InYearBalance / TotalExpenditure) * 100, NULL) AS 'InYearBalance',
       IIF(TotalExpenditure != 0, (RevenueReserve / TotalExpenditure) * 100, NULL) AS 'RevenueReserve'
FROM Financial
WHERE RunType = 'default'
GO

DROP VIEW IF EXISTS VW_BalanceSchoolDefaultPercentIncome
GO

CREATE VIEW VW_BalanceSchoolDefaultPercentIncome AS
SELECT RunId,
       URN,
       OverallPhase,
       FinanceType,
       IIF(TotalIncome != 0, (InYearBalance / TotalIncome) * 100, NULL) AS 'InYearBalance',
       IIF(TotalIncome != 0, (RevenueReserve / TotalIncome) * 100, NULL) AS 'RevenueReserve'
FROM Financial
WHERE RunType = 'default'
GO

DROP VIEW IF EXISTS VW_BalanceSchoolDefaultPerUnit
GO

CREATE VIEW VW_BalanceSchoolDefaultPerUnit AS
SELECT RunId,
       URN,
       OverallPhase,
       FinanceType,
       IIF(TotalPupils != 0, InYearBalance / TotalPupils, NULL) AS 'InYearBalance',
       IIF(TotalPupils != 0, RevenueReserve / TotalPupils, NULL) AS 'RevenueReserve'
FROM Financial
WHERE RunType = 'default'
GO

DROP VIEW IF EXISTS VW_BalanceSchoolDefaultNormalisedActual
GO

CREATE VIEW VW_BalanceSchoolDefaultNormalisedActual AS
SELECT RunId,
       URN,
       OverallPhase,
       FinanceType,
       IIF(InYearBalance > 0, InYearBalance, NULL) AS 'InYearBalance',
       IIF(RevenueReserve > 0, RevenueReserve, NULL) AS 'RevenueReserve'
FROM Financial
WHERE RunType = 'default'
GO

DROP VIEW IF EXISTS VW_BalanceSchoolDefaultNormalisedPercentExpenditure
GO

CREATE VIEW VW_BalanceSchoolDefaultNormalisedPercentExpenditure AS
SELECT RunId,
       URN,
       OverallPhase,
       FinanceType,
       IIF((TotalExpenditure > 0 AND InYearBalance > 0) OR (TotalExpenditure < 0 AND InYearBalance < 0), (InYearBalance / TotalExpenditure) * 100, NULL) AS 'InYearBalance',
       IIF((TotalExpenditure > 0 AND RevenueReserve > 0) OR (TotalExpenditure < 0 AND RevenueReserve < 0), (RevenueReserve / TotalExpenditure) * 100, NULL) AS 'RevenueReserve'
FROM Financial
WHERE RunType = 'default'
GO

DROP VIEW IF EXISTS VW_BalanceSchoolDefaultNormalisedPercentIncome
GO

CREATE VIEW VW_BalanceSchoolDefaultNormalisedPercentIncome AS
SELECT RunId,
       URN,
       OverallPhase,
       FinanceType,
       IIF((TotalIncome > 0 AND InYearBalance > 0) OR (TotalIncome < 0 AND InYearBalance < 0), (InYearBalance / TotalIncome) * 100, NULL) AS 'InYearBalance',
       IIF((TotalIncome > 0 AND RevenueReserve > 0) OR (TotalIncome < 0 AND RevenueReserve < 0), (RevenueReserve / TotalIncome) * 100, NULL) AS 'RevenueReserve'
FROM Financial
WHERE RunType = 'default'
GO

DROP VIEW IF EXISTS VW_BalanceSchoolDefaultNormalisedPerUnit
GO

CREATE VIEW VW_BalanceSchoolDefaultNormalisedPerUnit AS
SELECT RunId,
       URN,
       OverallPhase,
       FinanceType,
       IIF((TotalPupils > 0 AND InYearBalance > 0) OR (TotalPupils < 0 AND InYearBalance < 0), InYearBalance / TotalPupils, NULL) AS 'InYearBalance',
       IIF((TotalPupils > 0 AND RevenueReserve > 0) OR (TotalPupils < 0 AND RevenueReserve < 0), RevenueReserve / TotalPupils, NULL) AS 'RevenueReserve'
FROM Financial
WHERE RunType = 'default'
GO
