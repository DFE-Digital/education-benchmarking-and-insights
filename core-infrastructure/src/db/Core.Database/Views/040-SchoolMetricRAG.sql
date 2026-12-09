CREATE OR ALTER VIEW [dbo].[SchoolMetricRAG] AS
SELECT
   s.URN,
   s.OverallPhase,
   s.LACode,
   s.TrustCompanyNumber,
   r.RunType,
   r.RunId,
   r.Category,
   r.SubCategory,
   r.Value,
   r.Median,
   r.DiffMedian,
   r.PercentDiff,
   r.Percentile,
   r.Decile,
   r.RAG
FROM dbo.School s
INNER JOIN dbo.MetricRAG r ON r.URN = s.URN;
GO
