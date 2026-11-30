DROP VIEW IF EXISTS VW_BalanceSchoolDefaultComparatorAveActual
GO

CREATE VIEW VW_BalanceSchoolDefaultComparatorAveActual AS
SELECT cs.URN
     , cs.RunId
     , Avg(CASE WHEN c.InYearBalance > 0 THEN c.InYearBalance END) AS 'InYearBalance'
     , Avg(CASE WHEN c.RevenueReserve > 0 THEN c.RevenueReserve END) AS 'RevenueReserve'
FROM ComparatorSet cs
         CROSS APPLY OPENJSON(cs.Pupil) WITH (ComparatorURN nvarchar(6) '$') j
         INNER JOIN Financial c
                    ON c.RunType = 'default'
                        AND c.RunId = cs.RunId
                        AND c.URN = j.ComparatorURN
WHERE cs.RunType = 'default'
GROUP BY cs.URN
       , cs.RunId
GO

DROP VIEW IF EXISTS VW_BalanceSchoolDefaultComparatorAvePercentExpenditure
GO

CREATE VIEW VW_BalanceSchoolDefaultComparatorAvePercentExpenditure AS
SELECT cs.URN
     , cs.RunId
     , Avg(CASE WHEN (c.TotalExpenditure > 0 AND c.InYearBalance > 0) OR (c.TotalExpenditure < 0 AND c.InYearBalance < 0) THEN (c.InYearBalance / c.TotalExpenditure) * 100 END) AS 'InYearBalance'
     , Avg(CASE WHEN (c.TotalExpenditure > 0 AND c.RevenueReserve > 0) OR (c.TotalExpenditure < 0 AND c.RevenueReserve < 0) THEN (c.RevenueReserve / c.TotalExpenditure) * 100 END) AS 'RevenueReserve'
FROM ComparatorSet cs
         CROSS APPLY OPENJSON(cs.Pupil) WITH (ComparatorURN nvarchar(6) '$') j
         INNER JOIN Financial c
                    ON c.RunType = 'default'
                        AND c.RunId = cs.RunId
                        AND c.URN = j.ComparatorURN
WHERE cs.RunType = 'default'
GROUP BY cs.URN
       , cs.RunId
GO

DROP VIEW IF EXISTS VW_BalanceSchoolDefaultComparatorAvePercentIncome
GO

CREATE VIEW VW_BalanceSchoolDefaultComparatorAvePercentIncome AS
SELECT cs.URN
     , cs.RunId
     , Avg(CASE WHEN (c.TotalIncome > 0 AND c.InYearBalance > 0) OR (c.TotalIncome < 0 AND c.InYearBalance < 0) THEN (c.InYearBalance / c.TotalIncome) * 100 END) AS 'InYearBalance'
     , Avg(CASE WHEN (c.TotalIncome > 0 AND c.RevenueReserve > 0) OR (c.TotalIncome < 0 AND c.RevenueReserve < 0) THEN (c.RevenueReserve / c.TotalIncome) * 100 END) AS 'RevenueReserve'
FROM ComparatorSet cs
         CROSS APPLY OPENJSON(cs.Pupil) WITH (ComparatorURN nvarchar(6) '$') j
         INNER JOIN Financial c
                    ON c.RunType = 'default'
                        AND c.RunId = cs.RunId
                        AND c.URN = j.ComparatorURN
WHERE cs.RunType = 'default'
GROUP BY cs.URN
       , cs.RunId
GO

DROP VIEW IF EXISTS VW_BalanceSchoolDefaultComparatorAvePerUnit
GO

CREATE VIEW VW_BalanceSchoolDefaultComparatorAvePerUnit AS
SELECT cs.URN
     , cs.RunId
     , Avg(CASE WHEN (c.TotalPupils > 0 AND c.InYearBalance > 0) OR (c.TotalPupils < 0 AND c.InYearBalance < 0) THEN c.InYearBalance / c.TotalPupils END) AS 'InYearBalance'
     , Avg(CASE WHEN (c.TotalPupils > 0 AND c.RevenueReserve > 0) OR (c.TotalPupils < 0 AND c.RevenueReserve < 0) THEN c.RevenueReserve / c.TotalPupils END) AS 'RevenueReserve'
FROM ComparatorSet cs
         CROSS APPLY OPENJSON(cs.Pupil) WITH (ComparatorURN nvarchar(6) '$') j
         INNER JOIN Financial c
                    ON c.RunType = 'default'
                        AND c.RunId = cs.RunId
                        AND c.URN = j.ComparatorURN
WHERE cs.RunType = 'default'
GROUP BY cs.URN
       , cs.RunId
GO
