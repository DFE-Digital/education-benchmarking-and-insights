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
        WITH (ONLINE = ON);
END
GO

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

IF NOT EXISTS (
    SELECT *
    FROM sys.indexes
    WHERE name = 'IX_LASchoolRiskIndicators_RunId_URN'
      AND object_id = OBJECT_ID('[dbo].[LASchoolRiskIndicators]')
)
BEGIN
    CREATE NONCLUSTERED INDEX [IX_LASchoolRiskIndicators_RunId_URN]
        ON [dbo].[LASchoolRiskIndicators] ([RunId], [URN])
        WITH (ONLINE = ON);
END
GO
