DROP VIEW IF EXISTS VW_BalanceSchoolDefaultNationalAveActual
GO

CREATE VIEW VW_BalanceSchoolDefaultNationalAveActual AS
SELECT RunId, OverallPhase, FinanceType, InYearBalance, RevenueReserve
FROM dbo.SchoolBalanceNationalAve
WHERE Dimension = N'Actual'
GO

DROP VIEW IF EXISTS VW_BalanceSchoolDefaultNationalAvePercentExpenditure
GO

CREATE VIEW VW_BalanceSchoolDefaultNationalAvePercentExpenditure AS
SELECT RunId, OverallPhase, FinanceType, InYearBalance, RevenueReserve
FROM dbo.SchoolBalanceNationalAve
WHERE Dimension = N'PercentExpenditure'
GO

DROP VIEW IF EXISTS VW_BalanceSchoolDefaultNationalAvePercentIncome
GO

CREATE VIEW VW_BalanceSchoolDefaultNationalAvePercentIncome AS
SELECT RunId, OverallPhase, FinanceType, InYearBalance, RevenueReserve
FROM dbo.SchoolBalanceNationalAve
WHERE Dimension = N'PercentIncome'
GO

DROP VIEW IF EXISTS VW_BalanceSchoolDefaultNationalAvePerUnit
GO

CREATE VIEW VW_BalanceSchoolDefaultNationalAvePerUnit AS
SELECT RunId, OverallPhase, FinanceType, InYearBalance, RevenueReserve
FROM dbo.SchoolBalanceNationalAve
WHERE Dimension = N'PerUnit'
GO
