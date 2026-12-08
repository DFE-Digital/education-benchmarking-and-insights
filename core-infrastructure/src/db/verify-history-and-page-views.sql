/*
    Verification & Before/After Benchmark Script for History & Page-Table Layer (Items 7 and 4)
    Run against equivalent Before (main) and After (tech-debt/view-speedups-history-and-page-views) databases
    in SSMS / Azure Data Studio and compare the Messages tab (logical reads + CPU time).
*/

SET NOCOUNT ON;

-- 1. Structural check (after deployment: all 5 entity-leading indexes should exist)
SELECT
    OBJECT_NAME(i.object_id) AS TableName,
    i.name                   AS IndexName,
    i.type_desc              AS IndexType
FROM sys.indexes i
WHERE i.name IN (
    N'IX_Financial_RunType_URN_RunId',
    N'IX_NonFinancial_RunType_URN_RunId',
    N'IX_TrustFinancial_RunType_CompanyNumber_RunId',
    N'IX_LocalAuthorityFinancial_RunType_LaCode_RunId',
    N'IX_ComparatorSet_RunType_URN_RunId'
)
ORDER BY TableName, IndexName;

-- 2. Pick real sample entities & 5-year range
DECLARE @EndYear int = (SELECT CAST(Value AS int) FROM dbo.Parameters WHERE Name = N'LatestAARYear');
DECLARE @StartYear int = @EndYear - 4;
DECLARE @EndYearStr nvarchar(50) = CAST(@EndYear AS nvarchar(50));
DECLARE @StartYearStr nvarchar(50) = CAST(@StartYear AS nvarchar(50));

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
   AND f.RunId = @EndYearStr
   AND f.URN = s.URN
WHERE s.TrustCompanyNumber IS NOT NULL
  AND s.LACode IS NOT NULL
ORDER BY s.URN;

SET STATISTICS IO ON;
SET STATISTICS TIME ON;

PRINT '=== 1. Trust 5-year history (Item 7: int vs nvarchar RunId + IX_TrustFinancial_RunType_CompanyNumber_RunId) ===';
SELECT *
FROM dbo.VW_TrustFinancialDefault
WHERE CompanyNumber = @SampleCompanyNumber
  AND RunId BETWEEN @StartYearStr AND @EndYearStr;

PRINT '=== 2. LocalAuthority 5-year history (Item 7: IX_LocalAuthorityFinancial_RunType_LaCode_RunId) ===';
SELECT *
FROM dbo.VW_LocalAuthorityFinancialDefaultActual
WHERE LaCode = @SampleLACode
  AND RunId BETWEEN @StartYearStr AND @EndYearStr;

PRINT '=== 3. School Expenditure 5-year history (Item 7: IX_Financial_RunType_URN_RunId) ===';
SELECT *
FROM dbo.VW_ExpenditureSchoolDefaultActual
WHERE URN = @SampleURN
  AND RunId BETWEEN @StartYearStr AND @EndYearStr;

PRINT '=== 4. School Census 5-year history (Item 7: IX_NonFinancial_RunType_URN_RunId) ===';
SELECT *
FROM dbo.VW_CensusSchoolDefaultActual
WHERE URN = @SampleURN
  AND RunId BETWEEN @StartYearStr AND @EndYearStr;

PRINT '=== 5. Depth-4 Financial Summary by LA (Item 4) ===';
SELECT *
FROM dbo.VW_SchoolsFinancialSummaryDefaultCurrentPerUnit
WHERE LACode = @SampleLACode;

PRINT '=== 6. Depth-4 Workforce Summary by Trust (Item 4) ===';
SELECT *
FROM dbo.VW_SchoolsWorkforceSummaryDefaultCurrentPercentPupil
WHERE TrustCompanyNumber = @SampleCompanyNumber;

PRINT '=== 7. Depth-4 Senior Leadership by URN (Item 4) ===';
SELECT *
FROM dbo.VW_SchoolSeniorLeadershipCurrentDefaultPercentWorkforce
WHERE URN = @SampleURN;

PRINT '=== 8. Narrow Trust Balance & Income DefaultCurrent (Item 4) ===';
SELECT *
FROM dbo.VW_BalanceTrustDefaultCurrentPerUnit
WHERE CompanyNumber = @SampleCompanyNumber;

SELECT *
FROM dbo.VW_IncomeTrustDefaultPerUnit
WHERE CompanyNumber = @SampleCompanyNumber
  AND RunId BETWEEN @StartYearStr AND @EndYearStr;

PRINT '=== 9. IT Spend School DefaultCurrent (Item 4) ===';
SELECT *
FROM dbo.VW_ItSpendSchoolDefaultCurrentPerUnit
WHERE URN = @SampleURN;

SET STATISTICS IO OFF;
SET STATISTICS TIME OFF;
GO
