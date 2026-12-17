SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

DROP VIEW IF EXISTS dbo.VW_MetricRagTotals;
GO

CREATE VIEW dbo.VW_MetricRagTotals
WITH SCHEMABINDING
AS
SELECT
    RunType,
    RunId,
    URN,
    SUM(CASE WHEN RAG = N'red' THEN 1 ELSE 0 END)   AS RedCount,
    SUM(CASE WHEN RAG = N'amber' THEN 1 ELSE 0 END) AS AmberCount,
    SUM(CASE WHEN RAG = N'green' THEN 1 ELSE 0 END) AS GreenCount,
    COUNT_BIG(*)                                    AS RowCountBig
FROM dbo.MetricRAG
WHERE SubCategory = N'Total'
  AND Category <> N'Other costs'
GROUP BY
    RunType,
    RunId,
    URN;
GO

CREATE UNIQUE CLUSTERED INDEX IX_VW_MetricRagTotals
    ON dbo.VW_MetricRagTotals (RunType, RunId, URN);
GO
