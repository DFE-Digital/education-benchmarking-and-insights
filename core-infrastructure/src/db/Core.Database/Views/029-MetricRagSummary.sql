DROP VIEW IF EXISTS VW_MetricRagSummaryExcludingOther;
GO

CREATE VIEW VW_MetricRagSummaryExcludingOther AS
SELECT
    mr.URN,
    mr.RunType,
    mr.RunId,
    s.OverallPhase,
    s.SchoolName,
    s.TrustCompanyNumber,
    s.LACode,
    s.FinanceType,
    mr.RedCount,
    mr.AmberCount,
    mr.GreenCount
FROM (
    SELECT
        URN,
        RunType,
        RunId,
        SUM(CASE WHEN RAG = 'red' THEN 1 ELSE 0 END) AS RedCount,
        SUM(CASE WHEN RAG = 'amber' THEN 1 ELSE 0 END) AS AmberCount,
        SUM(CASE WHEN RAG = 'green' THEN 1 ELSE 0 END) AS GreenCount
    FROM MetricRAG
    WHERE SubCategory = 'Total'
      AND Category <> 'Other costs'
    GROUP BY
        URN,
        RunType,
        RunId
) mr
INNER JOIN School s ON mr.URN = s.URN;
GO

DROP VIEW IF EXISTS VW_MetricRagSummaryExcludingOtherDefaultCurrent;
GO

CREATE VIEW VW_MetricRagSummaryExcludingOtherDefaultCurrent AS
SELECT
    mr.URN,
    s.OverallPhase,
    s.SchoolName,
    s.TrustCompanyNumber,
    s.LACode,
    s.FinanceType,
    mr.RedCount,
    mr.AmberCount,
    mr.GreenCount
FROM (
    SELECT
        URN,
        SUM(CASE WHEN RAG = 'red' THEN 1 ELSE 0 END) AS RedCount,
        SUM(CASE WHEN RAG = 'amber' THEN 1 ELSE 0 END) AS AmberCount,
        SUM(CASE WHEN RAG = 'green' THEN 1 ELSE 0 END) AS GreenCount
    FROM MetricRAG
    WHERE RunType = 'default'
      AND RunId = (
          SELECT Value
          FROM Parameters
          WHERE Name = 'CurrentYear'
      )
      AND SubCategory = 'Total'
      AND Category <> 'Other costs'
    GROUP BY
        URN
) mr
INNER JOIN School s ON mr.URN = s.URN;
GO
