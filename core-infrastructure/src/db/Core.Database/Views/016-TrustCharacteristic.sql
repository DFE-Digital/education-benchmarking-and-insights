DROP VIEW IF EXISTS VW_TrustCharacteristics
GO

CREATE VIEW VW_TrustCharacteristics AS
SELECT t.CompanyNumber,
       t.TrustName,
       CONVERT(float, tf.TotalIncome) AS TotalIncome,
       tnf.TotalPupils,
       st.SchoolsInTrust,
       t.OpenDate,
       tnf.PercentFreeSchoolMeals,
       tnf.PercentSpecialEducationNeeds,
       tnf.TotalInternalFloorArea,
       sp.PhasesCovered
FROM dbo.Trust t
    LEFT JOIN dbo.Parameters p
        ON p.Name = N'CurrentYear'
    OUTER APPLY (
        SELECT COUNT(s.URN) AS SchoolsInTrust
        FROM dbo.School s
        WHERE s.TrustCompanyNumber = t.CompanyNumber
          AND EXISTS (
              SELECT 1
              FROM dbo.Financial f
              WHERE f.RunType = N'default'
                AND f.RunId = p.Value
                AND f.URN = s.URN
          )
        HAVING COUNT(s.URN) > 0
    ) st
    OUTER APPLY (
        SELECT NULLIF(
                   CONCAT(N'[', STRING_AGG(CONCAT(N'{"phase":"', pc.OverallPhase, N'","count":', pc.PhaseCount, N'}'), N','), N']'),
                   N'[]'
               ) AS PhasesCovered
        FROM (
            SELECT s.OverallPhase,
                   COUNT(s.OverallPhase) AS PhaseCount
            FROM dbo.School s
            WHERE s.TrustCompanyNumber = t.CompanyNumber
              AND EXISTS (
                  SELECT 1
                  FROM dbo.Financial f
                  WHERE f.RunType = N'default'
                    AND f.RunId = p.Value
                    AND f.URN = s.URN
              )
            GROUP BY s.OverallPhase
        ) pc
    ) sp
    OUTER APPLY (
        SELECT CONVERT(float, SUM(nf.TotalPupils))                    AS TotalPupils,
               CONVERT(float, AVG(nf.PercentFreeSchoolMeals))         AS PercentFreeSchoolMeals,
               CONVERT(float, AVG(nf.PercentSpecialEducationNeeds))   AS PercentSpecialEducationNeeds,
               CONVERT(float, SUM(nf.TotalInternalFloorArea))         AS TotalInternalFloorArea
        FROM dbo.School s
            INNER JOIN dbo.NonFinancial nf
                ON nf.RunType = N'default'
               AND nf.RunId = p.Value
               AND nf.URN = s.URN
        WHERE s.TrustCompanyNumber = t.CompanyNumber
        HAVING COUNT(nf.URN) > 0
    ) tnf
    LEFT JOIN dbo.TrustFinancial tf
        ON tf.RunType = N'default'
       AND tf.RunId = p.Value
       AND tf.CompanyNumber = t.CompanyNumber;
GO
