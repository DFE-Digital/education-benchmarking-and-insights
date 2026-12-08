/*
    Verification & Before/After Benchmark Script for Sweet-Spot View Speedups
    Run against equivalent Before (main) and After (tech-debt/view-performance-speedups) databases
    in SSMS / Azure Data Studio and compare the Messages tab (logical reads + CPU time).
*/

SET NOCOUNT ON;

-- 1. Structural check (after deployment: all 4 objects should exist)
SELECT
    OBJECT_NAME(i.object_id) AS ObjectName,
    i.name                   AS IndexName,
    i.type_desc              AS IndexType
FROM sys.indexes i
WHERE i.name IN (
    N'IX_School_LACode_FinanceType_OverallPhase',
    N'IX_School_TrustCompanyNumber_OverallPhase',
    N'IX_IVW_MetricRagTotals',
    N'IX_IVW_SchoolPhaseFinanceType'
)
ORDER BY ObjectName, IndexName;

-- 2. Pick real sample entities from the current database
DECLARE @CurrentYear nvarchar(50) = (SELECT Value FROM dbo.Parameters WHERE Name = N'CurrentYear');
DECLARE @SampleURN nvarchar(6);
DECLARE @SampleCompanyNumber nvarchar(8);
DECLARE @SampleLACode nvarchar(3);

SELECT TOP (1)
    @SampleURN = s.URN,
    @SampleCompanyNumber = s.TrustCompanyNumber,
    @SampleLACode = s.LACode
FROM dbo.School s
INNER JOIN dbo.Financial f
    ON f.RunType = N'default'
   AND f.RunId = @CurrentYear
   AND f.URN = s.URN
WHERE s.TrustCompanyNumber IS NOT NULL
  AND s.LACode IS NOT NULL
ORDER BY s.URN;

PRINT CONCAT('Testing with CurrentYear=', @CurrentYear, ', URN=', @SampleURN, ', CompanyNumber=', @SampleCompanyNumber, ', LACode=', @SampleLACode);

-- 3. Enable IO & CPU timing for before/after comparison
SET STATISTICS IO ON;
SET STATISTICS TIME ON;

PRINT '=== 1. VW_YearsOverallPhase (Item 5) ===';
SELECT OverallPhase, FinanceType, EndYear, StartYear
FROM dbo.VW_YearsOverallPhase;

PRINT '=== 2. VW_MetricRagSummaryExcludingOtherDefaultCurrent by URN (Item 2) ===';
SELECT *
FROM dbo.VW_MetricRagSummaryExcludingOtherDefaultCurrent
WHERE URN = @SampleURN;

PRINT '=== 3. VW_MetricRagSummaryExcludingOtherDefaultCurrent by Trust (Items 2 + 6) ===';
SELECT *
FROM dbo.VW_MetricRagSummaryExcludingOtherDefaultCurrent
WHERE TrustCompanyNumber = @SampleCompanyNumber;

PRINT '=== 4. VW_MetricRagSummaryExcludingOtherDefaultCurrent by LA (Items 2 + 6) ===';
SELECT *
FROM dbo.VW_MetricRagSummaryExcludingOtherDefaultCurrent
WHERE LACode = @SampleLACode;

PRINT '=== 5. SchoolCharacteristic single school (Item 3) ===';
SELECT *
FROM dbo.SchoolCharacteristic
WHERE URN = @SampleURN;

PRINT '=== 6. SchoolCharacteristic 30-school comparator batch (Item 3) ===';
SELECT sc.*
FROM dbo.SchoolCharacteristic sc
WHERE sc.URN IN (
    SELECT TOP (30) URN
    FROM dbo.School
    WHERE TrustCompanyNumber IS NOT NULL
    ORDER BY URN
);

PRINT '=== 7. VW_TrustCharacteristics single trust (Item 3) ===';
SELECT *
FROM dbo.VW_TrustCharacteristics
WHERE CompanyNumber = @SampleCompanyNumber;

PRINT '=== 8. VW_TrustSummary single trust (Item 3) ===';
SELECT *
FROM dbo.VW_TrustSummary
WHERE CompanyNumber = @SampleCompanyNumber;

PRINT '=== 9. VW_LASchoolRisksDefaultCurrent by LA (Item 6) ===';
SELECT *
FROM dbo.VW_LASchoolRisksDefaultCurrent
WHERE LACode = @SampleLACode;

PRINT '=== 10. SchoolMetricRAG by Trust (Items 5 + 6) ===';
SELECT *
FROM dbo.SchoolMetricRAG
WHERE TrustCompanyNumber = @SampleCompanyNumber
  AND RunType = N'default'
  AND RunId = @CurrentYear;

PRINT '=== 11. VW_LocalAuthorityFinancialHeadlineStatistics by LA (Item 5) ===';
SELECT *
FROM dbo.VW_LocalAuthorityFinancialHeadlineStatistics
WHERE LaCode = @SampleLACode;

PRINT '=== 12. VW_ItSpendTrustCurrentAllYearsActual by Trust (Item 5) ===';
SELECT *
FROM dbo.VW_ItSpendTrustCurrentAllYearsActual
WHERE CompanyNumber = @SampleCompanyNumber;

PRINT '=== 13. VW_ItSpendTrustCurrentPreviousYearActual by Trust (Item 5) ===';
SELECT *
FROM dbo.VW_ItSpendTrustCurrentPreviousYearActual
WHERE CompanyNumber = @SampleCompanyNumber;

SET STATISTICS IO OFF;
SET STATISTICS TIME OFF;
GO
