DROP VIEW IF EXISTS VW_BalanceTrustDefaultCurrentActual
GO

CREATE VIEW VW_BalanceTrustDefaultCurrentActual AS
SELECT t.CompanyNumber,
       t.TrustName,
       f.InYearBalance,
       CASE WHEN f.CompanyNumber IS NOT NULL THEN ISNULL(f.InYearBalanceCS, 0) END AS 'InYearBalanceCS',
       f.InYearBalance - ISNULL(f.InYearBalanceCS, 0) AS 'InYearBalanceSchool',
       f.RevenueReserve
FROM dbo.Trust t
LEFT JOIN dbo.Parameters p ON p.Name = N'CurrentYear'
LEFT JOIN dbo.TrustFinancial f
    ON f.RunType = N'default'
   AND f.RunId = p.Value
   AND f.CompanyNumber = t.CompanyNumber
GO


DROP VIEW IF EXISTS VW_BalanceTrustDefaultCurrentPercentExpenditure
GO

CREATE VIEW VW_BalanceTrustDefaultCurrentPercentExpenditure AS
SELECT t.CompanyNumber,
       t.TrustName,
       (f.InYearBalance / d.Exp) * 100                                                                AS 'InYearBalance',
       (CASE WHEN f.CompanyNumber IS NOT NULL THEN ISNULL(f.InYearBalanceCS, 0) END / d.Exp) * 100 AS 'InYearBalanceCS',
       ((f.InYearBalance - ISNULL(f.InYearBalanceCS, 0)) / d.Exp) * 100                             AS 'InYearBalanceSchool',
       (f.RevenueReserve / d.Exp) * 100                                                               AS 'RevenueReserve'
FROM dbo.Trust t
LEFT JOIN dbo.Parameters p ON p.Name = N'CurrentYear'
LEFT JOIN dbo.TrustFinancial f
    ON f.RunType = N'default'
   AND f.RunId = p.Value
   AND f.CompanyNumber = t.CompanyNumber
CROSS APPLY (SELECT NULLIF(f.TotalExpenditure, 0.0) AS Exp) d
GO

DROP VIEW IF EXISTS VW_BalanceTrustDefaultCurrentPercentIncome
GO

CREATE VIEW VW_BalanceTrustDefaultCurrentPercentIncome AS
SELECT t.CompanyNumber,
       t.TrustName,
       (f.InYearBalance / d.Inc) * 100                                                                AS 'InYearBalance',
       (CASE WHEN f.CompanyNumber IS NOT NULL THEN ISNULL(f.InYearBalanceCS, 0) END / d.Inc) * 100 AS 'InYearBalanceCS',
       ((f.InYearBalance - ISNULL(f.InYearBalanceCS, 0)) / d.Inc) * 100                             AS 'InYearBalanceSchool',
       (f.RevenueReserve / d.Inc) * 100                                                               AS 'RevenueReserve'
FROM dbo.Trust t
LEFT JOIN dbo.Parameters p ON p.Name = N'CurrentYear'
LEFT JOIN dbo.TrustFinancial f
    ON f.RunType = N'default'
   AND f.RunId = p.Value
   AND f.CompanyNumber = t.CompanyNumber
CROSS APPLY (SELECT NULLIF(f.TotalIncome, 0.0) AS Inc) d
GO

DROP VIEW IF EXISTS VW_BalanceTrustDefaultCurrentPerUnit
GO

CREATE VIEW VW_BalanceTrustDefaultCurrentPerUnit AS
SELECT t.CompanyNumber,
       t.TrustName,
       f.InYearBalance / d.Pupils                                                                AS 'InYearBalance',
       CASE WHEN f.CompanyNumber IS NOT NULL THEN ISNULL(f.InYearBalanceCS, 0) END / d.Pupils AS 'InYearBalanceCS',
       (f.InYearBalance - ISNULL(f.InYearBalanceCS, 0)) / d.Pupils                             AS 'InYearBalanceSchool',
       f.RevenueReserve / d.Pupils                                                               AS 'RevenueReserve'
FROM dbo.Trust t
LEFT JOIN dbo.Parameters p ON p.Name = N'CurrentYear'
LEFT JOIN dbo.TrustFinancial f
    ON f.RunType = N'default'
   AND f.RunId = p.Value
   AND f.CompanyNumber = t.CompanyNumber
CROSS APPLY (SELECT NULLIF(f.TotalPupils, 0.0) AS Pupils) d
GO

DROP VIEW IF EXISTS VW_BalanceTrustDefaultActual
GO

CREATE VIEW VW_BalanceTrustDefaultActual AS
SELECT f.CompanyNumber,
       f.RunId,
       f.InYearBalance,
       f.RevenueReserve
FROM dbo.TrustFinancial f
WHERE f.RunType = N'default'
GO

DROP VIEW IF EXISTS VW_BalanceTrustDefaultPercentExpenditure
GO

CREATE VIEW VW_BalanceTrustDefaultPercentExpenditure AS
SELECT f.CompanyNumber,
       f.RunId,
       (f.InYearBalance / d.Exp) * 100  AS 'InYearBalance',
       (f.RevenueReserve / d.Exp) * 100 AS 'RevenueReserve'
FROM dbo.TrustFinancial f
CROSS APPLY (SELECT NULLIF(f.TotalExpenditure, 0.0) AS Exp) d
WHERE f.RunType = N'default'
GO

DROP VIEW IF EXISTS VW_BalanceTrustDefaultPercentIncome
GO

CREATE VIEW VW_BalanceTrustDefaultPercentIncome AS
SELECT f.CompanyNumber,
       f.RunId,
       (f.InYearBalance / d.Inc) * 100  AS 'InYearBalance',
       (f.RevenueReserve / d.Inc) * 100 AS 'RevenueReserve'
FROM dbo.TrustFinancial f
CROSS APPLY (SELECT NULLIF(f.TotalIncome, 0.0) AS Inc) d
WHERE f.RunType = N'default'
GO

DROP VIEW IF EXISTS VW_BalanceTrustDefaultPerUnit
GO

CREATE VIEW VW_BalanceTrustDefaultPerUnit AS
SELECT f.CompanyNumber,
       f.RunId,
       f.InYearBalance / d.Pupils  AS 'InYearBalance',
       f.RevenueReserve / d.Pupils AS 'RevenueReserve'
FROM dbo.TrustFinancial f
CROSS APPLY (SELECT NULLIF(f.TotalPupils, 0.0) AS Pupils) d
WHERE f.RunType = N'default'
GO
