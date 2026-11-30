DROP VIEW IF EXISTS VW_BalanceSchoolDefaultNationalAveActual
GO

CREATE VIEW VW_BalanceSchoolDefaultNationalAveActual AS
SELECT RunId
     , OverallPhase
     , FinanceType
     , Avg(CASE WHEN InYearBalance > 0 THEN InYearBalance END) AS 'InYearBalance'
     , Avg(CASE WHEN RevenueReserve > 0 THEN RevenueReserve END) AS 'RevenueReserve'
FROM Financial
WHERE RunType = 'default'
GROUP BY RunId
       , FinanceType
       , OverallPhase
GO

DROP VIEW IF EXISTS VW_BalanceSchoolDefaultNationalAvePercentExpenditure
GO

CREATE VIEW VW_BalanceSchoolDefaultNationalAvePercentExpenditure AS
SELECT RunId
     , OverallPhase
     , FinanceType
     , Avg(CASE WHEN (TotalExpenditure > 0 AND InYearBalance > 0) OR (TotalExpenditure < 0 AND InYearBalance < 0) THEN (InYearBalance / TotalExpenditure) * 100 END) AS 'InYearBalance'
     , Avg(CASE WHEN (TotalExpenditure > 0 AND RevenueReserve > 0) OR (TotalExpenditure < 0 AND RevenueReserve < 0) THEN (RevenueReserve / TotalExpenditure) * 100 END) AS 'RevenueReserve'
FROM Financial
WHERE RunType = 'default'
GROUP BY RunId
       , FinanceType
       , OverallPhase
GO

DROP VIEW IF EXISTS VW_BalanceSchoolDefaultNationalAvePercentIncome
GO

CREATE VIEW VW_BalanceSchoolDefaultNationalAvePercentIncome AS
SELECT RunId
     , OverallPhase
     , FinanceType
     , Avg(CASE WHEN (TotalIncome > 0 AND InYearBalance > 0) OR (TotalIncome < 0 AND InYearBalance < 0) THEN (InYearBalance / TotalIncome) * 100 END) AS 'InYearBalance'
     , Avg(CASE WHEN (TotalIncome > 0 AND RevenueReserve > 0) OR (TotalIncome < 0 AND RevenueReserve < 0) THEN (RevenueReserve / TotalIncome) * 100 END) AS 'RevenueReserve'
FROM Financial
WHERE RunType = 'default'
GROUP BY RunId
       , FinanceType
       , OverallPhase
GO

DROP VIEW IF EXISTS VW_BalanceSchoolDefaultNationalAvePerUnit
GO

CREATE VIEW VW_BalanceSchoolDefaultNationalAvePerUnit AS
SELECT RunId
     , OverallPhase
     , FinanceType
     , Avg(CASE WHEN (TotalPupils > 0 AND InYearBalance > 0) OR (TotalPupils < 0 AND InYearBalance < 0) THEN InYearBalance / TotalPupils END) AS 'InYearBalance'
     , Avg(CASE WHEN (TotalPupils > 0 AND RevenueReserve > 0) OR (TotalPupils < 0 AND RevenueReserve < 0) THEN RevenueReserve / TotalPupils END) AS 'RevenueReserve'
FROM Financial
WHERE RunType = 'default'
GROUP BY RunId
       , FinanceType
       , OverallPhase
GO
