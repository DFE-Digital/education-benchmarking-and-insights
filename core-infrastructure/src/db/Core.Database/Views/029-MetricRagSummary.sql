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
FROM dbo.IVW_MetricRagTotals mr WITH (NOEXPAND)
INNER JOIN dbo.School s ON mr.URN = s.URN;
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
FROM dbo.IVW_MetricRagTotals mr WITH (NOEXPAND)
INNER JOIN dbo.School s ON mr.URN = s.URN
INNER JOIN dbo.Parameters p ON mr.RunId = p.Value AND p.Name = N'CurrentYear'
WHERE mr.RunType = N'default';
GO
