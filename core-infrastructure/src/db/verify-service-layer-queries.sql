/*
    Verification & Before/After Benchmark Script for Service-Layer Round-Trip Cuts (Item 8)
    Compares the SQL work executed per request before vs after Item 8:
    1. Single-query pagination with COUNT(*) OVER() AS TotalCount vs 2 separate queries on VW_LASchoolRisksDefaultCurrent.
    2. Single cached load of VW_YearsOverallPhase vs repeated per-phase lookups on NationalAvgHistory requests.
*/

SET NOCOUNT ON;

DECLARE @SampleLACode nvarchar(3) = (SELECT TOP (1) LACode FROM dbo.School WHERE LACode IS NOT NULL ORDER BY URN);

SET STATISTICS IO ON;
SET STATISTICS TIME ON;

PRINT '=== 1A. BEFORE: Separate Paged Query + Count Query on VW_LASchoolRisksDefaultCurrent ===';
SELECT *
FROM dbo.VW_LASchoolRisksDefaultCurrent
WHERE LACode = @SampleLACode
ORDER BY Overall DESC
OFFSET 0 ROWS FETCH NEXT 15 ROWS ONLY;

SELECT COUNT(*) AS TotalCount
FROM dbo.VW_LASchoolRisksDefaultCurrent
WHERE LACode = @SampleLACode;

PRINT '=== 1B. AFTER: Single-Query Pagination with COUNT(*) OVER() ===';
SELECT *, COUNT(*) OVER() AS TotalCount
FROM dbo.VW_LASchoolRisksDefaultCurrent
WHERE LACode = @SampleLACode
ORDER BY Overall DESC
OFFSET 0 ROWS FETCH NEXT 15 ROWS ONLY;

PRINT '=== 2. Cached VW_YearsOverallPhase load (run once per 5 min instead of every GetNationalAvgHistoryAsync) ===';
SELECT OverallPhase, FinanceType, StartYear, EndYear
FROM dbo.VW_YearsOverallPhase;

SET STATISTICS IO OFF;
SET STATISTICS TIME OFF;
GO
