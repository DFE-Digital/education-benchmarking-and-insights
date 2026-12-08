DROP VIEW IF EXISTS VW_BalanceSchoolDefaultComparatorAveActual
GO

CREATE VIEW VW_BalanceSchoolDefaultComparatorAveActual AS
SELECT URN, RunId, InYearBalance, RevenueReserve
FROM dbo.SchoolBalanceComparatorAve
WHERE Dimension = N'Actual'
GO

DROP VIEW IF EXISTS VW_BalanceSchoolDefaultComparatorAvePercentExpenditure
GO

CREATE VIEW VW_BalanceSchoolDefaultComparatorAvePercentExpenditure AS
SELECT URN, RunId, InYearBalance, RevenueReserve
FROM dbo.SchoolBalanceComparatorAve
WHERE Dimension = N'PercentExpenditure'
GO

DROP VIEW IF EXISTS VW_BalanceSchoolDefaultComparatorAvePercentIncome
GO

CREATE VIEW VW_BalanceSchoolDefaultComparatorAvePercentIncome AS
SELECT URN, RunId, InYearBalance, RevenueReserve
FROM dbo.SchoolBalanceComparatorAve
WHERE Dimension = N'PercentIncome'
GO

DROP VIEW IF EXISTS VW_BalanceSchoolDefaultComparatorAvePerUnit
GO

CREATE VIEW VW_BalanceSchoolDefaultComparatorAvePerUnit AS
SELECT URN, RunId, InYearBalance, RevenueReserve
FROM dbo.SchoolBalanceComparatorAve
WHERE Dimension = N'PerUnit'
GO
