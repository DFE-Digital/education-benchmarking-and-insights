DROP VIEW IF EXISTS VW_BalanceTrustDefaultCurrentActual
GO

CREATE VIEW VW_BalanceTrustDefaultCurrentActual AS
SELECT t.CompanyNumber,
       t.TrustName,
       f.InYearBalance,
       f.InYearBalanceCS,
       f.InYearBalanceSchool,
       f.RevenueReserve
FROM Trust t
         LEFT JOIN (
             SELECT CompanyNumber,
                    InYearBalance,
                    ISNULL(InYearBalanceCS, 0) AS InYearBalanceCS,
                    InYearBalance - ISNULL(InYearBalanceCS, 0) AS InYearBalanceSchool,
                    RevenueReserve
             FROM TrustFinancial
             WHERE RunType = 'default'
               AND RunId = (SELECT Value FROM Parameters WHERE Name = 'CurrentYear')
         ) f ON f.CompanyNumber = t.CompanyNumber
GO


DROP VIEW IF EXISTS VW_BalanceTrustDefaultCurrentPercentExpenditure
GO

CREATE VIEW VW_BalanceTrustDefaultCurrentPercentExpenditure AS
SELECT t.CompanyNumber,
       t.TrustName,
       IIF(f.TotalExpenditure != 0, (f.InYearBalance / f.TotalExpenditure) * 100, NULL) AS 'InYearBalance',
       IIF(f.TotalExpenditure != 0, (f.InYearBalanceCS / f.TotalExpenditure) * 100, NULL) AS 'InYearBalanceCS',
       IIF(f.TotalExpenditure != 0, (f.InYearBalanceSchool / f.TotalExpenditure) * 100, NULL) AS 'InYearBalanceSchool',
       IIF(f.TotalExpenditure != 0, (f.RevenueReserve / f.TotalExpenditure) * 100, NULL) AS 'RevenueReserve'
FROM Trust t
         LEFT JOIN (
             SELECT CompanyNumber,
                    TotalExpenditure,
                    InYearBalance,
                    ISNULL(InYearBalanceCS, 0) AS InYearBalanceCS,
                    InYearBalance - ISNULL(InYearBalanceCS, 0) AS InYearBalanceSchool,
                    RevenueReserve
             FROM TrustFinancial
             WHERE RunType = 'default'
               AND RunId = (SELECT Value FROM Parameters WHERE Name = 'CurrentYear')
         ) f ON f.CompanyNumber = t.CompanyNumber
GO

DROP VIEW IF EXISTS VW_BalanceTrustDefaultCurrentPercentIncome
GO

CREATE VIEW VW_BalanceTrustDefaultCurrentPercentIncome AS
SELECT t.CompanyNumber,
       t.TrustName,
       IIF(f.TotalIncome != 0, (f.InYearBalance / f.TotalIncome) * 100, NULL) AS 'InYearBalance',
       IIF(f.TotalIncome != 0, (f.InYearBalanceCS / f.TotalIncome) * 100, NULL) AS 'InYearBalanceCS',
       IIF(f.TotalIncome != 0, (f.InYearBalanceSchool / f.TotalIncome) * 100, NULL) AS 'InYearBalanceSchool',
       IIF(f.TotalIncome != 0, (f.RevenueReserve / f.TotalIncome) * 100, NULL) AS 'RevenueReserve'
FROM Trust t
         LEFT JOIN (
             SELECT CompanyNumber,
                    TotalIncome,
                    InYearBalance,
                    ISNULL(InYearBalanceCS, 0) AS InYearBalanceCS,
                    InYearBalance - ISNULL(InYearBalanceCS, 0) AS InYearBalanceSchool,
                    RevenueReserve
             FROM TrustFinancial
             WHERE RunType = 'default'
               AND RunId = (SELECT Value FROM Parameters WHERE Name = 'CurrentYear')
         ) f ON f.CompanyNumber = t.CompanyNumber
GO

DROP VIEW IF EXISTS VW_BalanceTrustDefaultCurrentPerUnit
GO

CREATE VIEW VW_BalanceTrustDefaultCurrentPerUnit AS
SELECT t.CompanyNumber,
       t.TrustName,
       IIF(f.TotalPupils != 0, f.InYearBalance / f.TotalPupils, NULL) AS 'InYearBalance',
       IIF(f.TotalPupils != 0, f.InYearBalanceCS / f.TotalPupils, NULL) AS 'InYearBalanceCS',
       IIF(f.TotalPupils != 0, f.InYearBalanceSchool / f.TotalPupils, NULL) AS 'InYearBalanceSchool',
       IIF(f.TotalPupils != 0, f.RevenueReserve / f.TotalPupils, NULL) AS 'RevenueReserve'
FROM Trust t
         LEFT JOIN (
             SELECT CompanyNumber,
                    TotalPupils,
                    InYearBalance,
                    ISNULL(InYearBalanceCS, 0) AS InYearBalanceCS,
                    InYearBalance - ISNULL(InYearBalanceCS, 0) AS InYearBalanceSchool,
                    RevenueReserve
             FROM TrustFinancial
             WHERE RunType = 'default'
               AND RunId = (SELECT Value FROM Parameters WHERE Name = 'CurrentYear')
         ) f ON f.CompanyNumber = t.CompanyNumber
GO

DROP VIEW IF EXISTS VW_BalanceTrustDefaultActual
GO

CREATE VIEW VW_BalanceTrustDefaultActual AS
SELECT CompanyNumber,
       RunId,
       InYearBalance,
       RevenueReserve
FROM TrustFinancial
WHERE RunType = 'default'
GO

DROP VIEW IF EXISTS VW_BalanceTrustDefaultPercentExpenditure
GO

CREATE VIEW VW_BalanceTrustDefaultPercentExpenditure AS
SELECT CompanyNumber,
       RunId,
       IIF(TotalExpenditure != 0, (InYearBalance / TotalExpenditure) * 100, NULL) AS 'InYearBalance',
       IIF(TotalExpenditure != 0, (RevenueReserve / TotalExpenditure) * 100, NULL) AS 'RevenueReserve'
FROM TrustFinancial
WHERE RunType = 'default'
GO

DROP VIEW IF EXISTS VW_BalanceTrustDefaultPercentIncome
GO

CREATE VIEW VW_BalanceTrustDefaultPercentIncome AS
SELECT CompanyNumber,
       RunId,
       IIF(TotalIncome != 0, (InYearBalance / TotalIncome) * 100, NULL) AS 'InYearBalance',
       IIF(TotalIncome != 0, (RevenueReserve / TotalIncome) * 100, NULL) AS 'RevenueReserve'
FROM TrustFinancial
WHERE RunType = 'default'
GO

DROP VIEW IF EXISTS VW_BalanceTrustDefaultPerUnit
GO

CREATE VIEW VW_BalanceTrustDefaultPerUnit AS
SELECT CompanyNumber,
       RunId,
       IIF(TotalPupils != 0, InYearBalance / TotalPupils, NULL) AS 'InYearBalance',
       IIF(TotalPupils != 0, RevenueReserve / TotalPupils, NULL) AS 'RevenueReserve'
FROM TrustFinancial
WHERE RunType = 'default'
GO
