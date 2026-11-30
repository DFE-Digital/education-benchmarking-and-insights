DROP VIEW IF EXISTS VW_TrustCharacteristics
GO

CREATE VIEW VW_TrustCharacteristics AS
WITH currentYear AS (
    SELECT Value AS RunId
    FROM Parameters
    WHERE Name = 'CurrentYear'
),
phasesCount AS (
    SELECT s.TrustCompanyNumber AS CompanyNumber,
           s.OverallPhase,
           COUNT(s.URN) AS PhaseCount
    FROM School s
             INNER JOIN currentYear cy ON 1 = 1
             INNER JOIN Financial f
                        ON f.RunType = 'default'
                            AND f.RunId = cy.RunId
                            AND f.URN = s.URN
    WHERE s.TrustCompanyNumber IS NOT NULL
    GROUP BY s.TrustCompanyNumber, s.OverallPhase
),
trustSchools AS (
    SELECT CompanyNumber,
           SUM(PhaseCount) AS SchoolsInTrust,
           CONCAT('[', STRING_AGG(CONCAT('{"phase":"', OverallPhase, '","count":', PhaseCount, '}'), ','), ']') AS PhasesCovered
    FROM phasesCount
    GROUP BY CompanyNumber
),
census AS (
    SELECT s.TrustCompanyNumber AS CompanyNumber,
           CONVERT(float, SUM(nf.TotalPupils)) AS TotalPupils,
           CONVERT(float, AVG(nf.PercentFreeSchoolMeals)) AS PercentFreeSchoolMeals,
           CONVERT(float, AVG(nf.PercentSpecialEducationNeeds)) AS PercentSpecialEducationNeeds,
           CONVERT(float, SUM(nf.TotalInternalFloorArea)) AS TotalInternalFloorArea
    FROM NonFinancial nf
             INNER JOIN currentYear cy ON nf.RunId = cy.RunId
             INNER JOIN School s ON s.URN = nf.URN
    WHERE nf.RunType = 'default'
      AND s.TrustCompanyNumber IS NOT NULL
    GROUP BY s.TrustCompanyNumber
)
SELECT t.CompanyNumber,
       t.TrustName,
       CONVERT(float, tf.TotalIncome) AS 'TotalIncome',
       tnf.TotalPupils,
       ts.SchoolsInTrust,
       t.OpenDate,
       tnf.PercentFreeSchoolMeals,
       tnf.PercentSpecialEducationNeeds,
       tnf.TotalInternalFloorArea,
       ts.PhasesCovered
FROM Trust t
         LEFT JOIN currentYear cy ON 1 = 1
         LEFT OUTER JOIN trustSchools ts ON ts.CompanyNumber = t.CompanyNumber
         LEFT OUTER JOIN census tnf ON tnf.CompanyNumber = t.CompanyNumber
         LEFT OUTER JOIN TrustFinancial tf
                         ON tf.RunType = 'default'
                             AND tf.RunId = cy.RunId
                             AND tf.CompanyNumber = t.CompanyNumber
GO
