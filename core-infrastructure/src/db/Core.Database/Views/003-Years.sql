DROP VIEW IF EXISTS VW_YearsSchool
GO

CREATE VIEW VW_YearsSchool AS
SELECT s.URN,
       y.Value     AS 'EndYear',
       y.Value - 4 AS 'StartYear'
FROM School s
         INNER JOIN Parameters y
                    ON y.Name = CASE s.FinanceType
                                    WHEN 'Academy' THEN 'LatestAARYear'
                                    WHEN 'Maintained' THEN 'LatestCFRYear'
                                END
WHERE s.FinanceType IN ('Academy', 'Maintained')
GO

DROP VIEW IF EXISTS VW_YearsTrust
GO

CREATE VIEW VW_YearsTrust AS
SELECT t.CompanyNumber,
       y.Value     AS 'EndYear',
       y.Value - 4 AS 'StartYear'
FROM Trust t
         INNER JOIN Parameters y ON y.Name = 'LatestAARYear'
GO

DROP VIEW IF EXISTS VW_YearsLocalAuthority
GO

CREATE VIEW VW_YearsLocalAuthority AS
SELECT l.Code,
       y.Value     AS 'EndYear',
       y.Value - 4 AS 'StartYear'
FROM LocalAuthority l
         INNER JOIN Parameters y ON y.Name = 'LatestS251Year'
GO

DROP VIEW IF EXISTS VW_YearsOverallPhase
GO

CREATE VIEW VW_YearsOverallPhase AS
SELECT s.OverallPhase,
       s.FinanceType,
       y.Value     AS 'EndYear',
       y.Value - 4 AS 'StartYear'
FROM (SELECT OverallPhase, FinanceType
      FROM School
      WHERE FinanceType IN ('Academy', 'Maintained')
      GROUP BY OverallPhase, FinanceType) s
         INNER JOIN Parameters y
                    ON y.Name = CASE s.FinanceType
                                    WHEN 'Academy' THEN 'LatestAARYear'
                                    WHEN 'Maintained' THEN 'LatestCFRYear'
                                END
GO
