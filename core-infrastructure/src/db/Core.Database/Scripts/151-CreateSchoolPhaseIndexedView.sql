SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

DROP VIEW IF EXISTS dbo.IVW_SchoolPhaseFinanceType;
GO

CREATE VIEW dbo.IVW_SchoolPhaseFinanceType
WITH SCHEMABINDING
AS
SELECT
    FinanceType,
    OverallPhase,
    COUNT_BIG(*) AS SchoolCount
FROM dbo.School
GROUP BY
    FinanceType,
    OverallPhase;
GO

CREATE UNIQUE CLUSTERED INDEX IX_IVW_SchoolPhaseFinanceType
    ON dbo.IVW_SchoolPhaseFinanceType (FinanceType, OverallPhase);
GO
