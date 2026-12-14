/*
    Verification & Before/After Benchmark Script for Materialised ComparatorAve & NationalAve Views (Item 1)
    Run against equivalent Before (main) and After (tech-debt/view-speedups-materialised-averages) databases
    in SSMS / Azure Data Studio and compare the Messages tab (logical reads + CPU time).

    Note for manual SQL historical corrections outside the pipeline:
    If you ever run an ad-hoc SQL UPDATE/DELETE on Financial/NonFinancial/ComparatorSet for e.g. RunId '2023',
    run: EXEC dbo.usp_RefreshDefaultAverageTables @RunId = N'2023';
*/

SET NOCOUNT ON;

-- 1. Structural & row-count check (after deployment)
SELECT
    OBJECT_NAME(p.object_id) AS SummaryTable,
    SUM(p.rows)              AS TotalRows
FROM sys.partitions p
WHERE p.index_id IN (0, 1)
  AND p.object_id IN (
      OBJECT_ID(N'dbo.SchoolExpenditureComparatorAve'),
      OBJECT_ID(N'dbo.SchoolExpenditureNationalAve'),
      OBJECT_ID(N'dbo.SchoolIncomeComparatorAve'),
      OBJECT_ID(N'dbo.SchoolIncomeNationalAve'),
      OBJECT_ID(N'dbo.SchoolBalanceComparatorAve'),
      OBJECT_ID(N'dbo.SchoolBalanceNationalAve'),
      OBJECT_ID(N'dbo.SchoolCensusComparatorAve'),
      OBJECT_ID(N'dbo.SchoolCensusNationalAve')
  )
GROUP BY p.object_id
ORDER BY SummaryTable;

-- 2. Pick real sample entities & 5-year range
DECLARE @EndYear int = (SELECT CAST(Value AS int) FROM dbo.Parameters WHERE Name = N'LatestAARYear');
DECLARE @StartYear int = @EndYear - 4;
DECLARE @EndYearStr nvarchar(50) = CAST(@EndYear AS nvarchar(50));
DECLARE @StartYearStr nvarchar(50) = CAST(@StartYear AS nvarchar(50));

DECLARE @SampleURN nvarchar(6);
DECLARE @OverallPhase nvarchar(50);
DECLARE @FinanceType nvarchar(50);

SELECT TOP (1)
    @SampleURN = s.URN,
    @OverallPhase = s.OverallPhase,
    @FinanceType = s.FinanceType
FROM dbo.School s
INNER JOIN dbo.ComparatorSet cs
    ON cs.RunType = N'default'
   AND cs.RunId = @EndYearStr
   AND cs.URN = s.URN
ORDER BY s.URN;

SET STATISTICS IO ON;
SET STATISTICS TIME ON;

PRINT '=== 1. Single-School 5-Year Expenditure Comparator Averages ===';
SELECT *
FROM dbo.VW_ExpenditureSchoolDefaultComparatorAvgPerUnit
WHERE URN = @SampleURN
  AND RunId BETWEEN @StartYearStr AND @EndYearStr;

PRINT '=== 2. Single-School 5-Year Income Comparator Averages ===';
SELECT *
FROM dbo.VW_IncomeSchoolDefaultComparatorAvePerUnit
WHERE URN = @SampleURN
  AND RunId BETWEEN @StartYearStr AND @EndYearStr;

PRINT '=== 3. Single-School 5-Year Balance Comparator Averages ===';
SELECT *
FROM dbo.VW_BalanceSchoolDefaultComparatorAvePerUnit
WHERE URN = @SampleURN
  AND RunId BETWEEN @StartYearStr AND @EndYearStr;

PRINT '=== 4. Single-School 5-Year Census Comparator Averages ===';
SELECT *
FROM dbo.VW_CensusSchoolDefaultComparatorAveTotal
WHERE URN = @SampleURN
  AND RunId BETWEEN @StartYearStr AND @EndYearStr;

PRINT '=== 5. Uncached 5-Year National Averages (Expenditure & Census) ===';
SELECT *
FROM dbo.VW_ExpenditureSchoolDefaultNationalAvePerUnit
WHERE OverallPhase = @OverallPhase
  AND FinanceType = @FinanceType
  AND RunId BETWEEN @StartYearStr AND @EndYearStr;

SELECT *
FROM dbo.VW_CensusSchoolDefaultNationalAveTotal
WHERE OverallPhase = @OverallPhase
  AND FinanceType = @FinanceType
  AND RunId BETWEEN @StartYearStr AND @EndYearStr;

PRINT '=== 6. Full-View Scan (Top 1000 / SELECT * proxy) ===';
SELECT TOP (1000) *
FROM dbo.VW_ExpenditureSchoolDefaultComparatorAvgActual
WHERE RunId = @EndYearStr;

SET STATISTICS IO OFF;
SET STATISTICS TIME OFF;
GO
