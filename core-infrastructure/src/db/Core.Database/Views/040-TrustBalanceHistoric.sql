DROP VIEW IF EXISTS TrustBalanceHistoric
GO

CREATE VIEW TrustBalanceHistoric
AS
SELECT t.CompanyNumber,
       t.TrustName,
       f.RunId 'Year',
       f.TotalPupils,
       f.TotalIncome,
       f.TotalExpenditure,
       f.InYearBalance,
       f.RevenueReserve,
       f.TotalIncomeCS,
       f.TotalExpenditureCS,
       f.InYearBalanceCS
FROM dbo.Trust t
LEFT JOIN dbo.TrustFinancial f
    ON t.CompanyNumber = f.CompanyNumber
CROSS JOIN (SELECT Value FROM dbo.Parameters p WHERE p.Name = N'LatestAARYear') y
WHERE f.RunType = N'default'
  AND f.RunId BETWEEN CAST(CAST(y.Value AS int) - 5 AS nvarchar(50)) AND y.Value
GO
