-- Optimises VW_MetricRagSummaryExcludingOther and VW_MetricRagSummaryExcludingOtherDefaultCurrent (Views/029-MetricRagSummary.sql)
-- by covering the SubCategory = 'Total' aggregation filter and grouping keys without scanning non-Total rows.
IF NOT EXISTS (
    SELECT *
    FROM sys.indexes
    WHERE name = 'IX_MetricRAG_RunType_RunId_SubCategory'
      AND object_id = OBJECT_ID('[dbo].[MetricRAG]')
)
BEGIN
    CREATE NONCLUSTERED INDEX [IX_MetricRAG_RunType_RunId_SubCategory]
        ON [dbo].[MetricRAG] ([RunType], [RunId], [SubCategory], [URN])
        INCLUDE ([Category], [RAG])
        WHERE [SubCategory] = 'Total';
END
GO

-- Optimises VW_LASchoolRisksDefaultCurrent (Views/037-LASchoolRisks.sql)
-- by enabling direct seek on RunId = CurrentYear instead of scanning historical years under PK (URN, RunId).
IF NOT EXISTS (
    SELECT *
    FROM sys.indexes
    WHERE name = 'IX_LASchoolRiskIndicatorsHeaders_RunId_URN'
      AND object_id = OBJECT_ID('[dbo].[LASchoolRiskIndicatorsHeaders]')
)
BEGIN
    CREATE NONCLUSTERED INDEX [IX_LASchoolRiskIndicatorsHeaders_RunId_URN]
        ON [dbo].[LASchoolRiskIndicatorsHeaders] ([RunId], [URN])
        INCLUDE (
            [EducationalPerformance],
            [EducationalPerformanceMax],
            [Financial],
            [FinancialMax],
            [SchoolAndPupil],
            [SchoolAndPupilMax],
            [Overall],
            [OverallMax],
            [OverallGrade]
        )
        WITH (ONLINE = ON);
END
GO
