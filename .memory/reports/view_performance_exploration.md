# Exploring View Performance in Core Infrastructure

## Current Landscape and Infrastructure Constraints

Across [Scripts](../../core-infrastructure/src/db/Core.Database/Scripts) and [Views](../../core-infrastructure/src/db/Core.Database/Views), the database originally defined **232 active views**:

- **Depth 1 (base table projections):** 65 views
- **Depth 2 (filtered or normalised views):** 80 views
- **Depth 3 (current-year, comparator-set average, and national average views):** 72 views
- **Depth 4 (summary current-year views):** 9 views
- **Depth 5 (legacy historic census average views):** 6 views

Of those 232 views, **207 are transitively used** by `Platform.Sql` query builders, `Platform.Api.*` services, or Azure AI Search indexers, while **25 are orphaned legacy views** (including all 6 depth-5 views).

> [!IMPORTANT]
> **Compute vs Storage Asymmetry:** In [variables.tf](../../core-infrastructure/terraform/variables.tf), Azure SQL Database runs on DTU Standard tiers: `S0` (10 DTUs) in development, `S1` (20 DTUs) in test and pre-production, and `S2` (50 DTUs) in production, each with a `5 GB` maximum size. Storage footprint is small (~22,000 schools across ~5 to 6 years), whereas CPU and I/O DTUs are tight and easily saturated by repeated runtime calculations.

Crucially, the workload is overwhelmingly **read-heavy with batch writes**:

1. **`default` data** (`RunType = 'default'`) is bulk-replaced per `RunId` by `data-pipeline` in [database.py](../../data-pipeline/src/pipeline/utils/database.py) only during scheduled data releases, followed by `PipelineJobDefaultFinished` in [OrchestratorFunctions.cs](../../platform/src/apis/Platform.Orchestrator/Functions/OrchestratorFunctions.cs) which triggers Azure AI Search indexers and flushes Redis keys.
2. **`custom` data** (`RunType = 'custom'`) writes isolated single-school rows with non-integer string `RunId` identifiers for user customisations and never affects `Default`, `DefaultCurrent`, `ComparatorAve`, or `NationalAve` views.

## Anatomy of the View Nesting

Views in `core-infrastructure` were layered as a code-reuse mechanism across four orthogonal concerns: unit/ratio maths, `RunType` filtering and zero/negative normalisation, temporal slicing (`CurrentYear`), and peer/national aggregation.

```mermaid
flowchart TD
    subgraph BaseTables["Base Tables"]
        F["Financial / NonFinancial / TrustFinancial"]
        CS["ComparatorSet (JSON Pupil and Building)"]
        P["Parameters (CurrentYear)"]
        S["School / Trust / LocalAuthority"]
    end

    subgraph Layer1["Layer 1: Unit and Ratio Views"]
        V1["VW_ExpenditureSchoolPerUnit (42 IIF divisions)"]
        V1S["VW_SchoolsFinancialSummaryActual (early LEFT JOIN School)"]
    end

    subgraph Layer2["Layer 2: Filtering and Normalisation"]
        V2D["VW_ExpenditureSchoolDefaultPerUnit (WHERE RunType = default)"]
        V2N["VW_ExpenditureSchoolDefaultNormalisedPerUnit (42 x 3x IIF checks)"]
        V2S["VW_SchoolsFinancialSummaryPerUnit (ratio maths after join)"]
    end

    subgraph Layer3["Layer 3: Slicing and Aggregations"]
        V3C["VW_ExpenditureSchoolDefaultCurrentPerUnit (JOIN School + Parameters)"]
        V3Comp["VW_ExpenditureSchoolDefaultComparatorAvgPerUnit (2x OPENJSON + FULL JOIN)"]
        V3Nat["VW_ExpenditureSchoolDefaultNationalAvePerUnit (GROUP BY Phase, FinanceType)"]
        V3S["VW_SchoolsFinancialSummaryDefaultPerUnit (WHERE RunType = default)"]
    end

    subgraph Layer4["Layer 4: Summary Current Slice"]
        V4S["VW_SchoolsFinancialSummaryDefaultCurrentPerUnit (WHERE RunId = CurrentYear)"]
    end

    F --> V1
    F --> V1S
    S --> V1S
    V1 --> V2D
    V1 --> V2N
    V1S --> V2S
    V2D --> V3C
    S --> V3C
    P --> V3C
    V2N --> V3Comp
    CS --> V3Comp
    V2N --> V3Nat
    V2S --> V3S
    V3S --> V4S
    P --> V4S
```

## Six Root Causes Degrading View Performance

Because standard SQL Server views are unmaterialised macros, the query optimiser expands every nested view inline before compiling an execution plan. Deeper nesting compounded six concrete issues found in the repository:

### 1. Combinatorial Expression Explosion and `SELECT *`

In [011-ExpenditureSchool.sql](../../core-infrastructure/src/db/Core.Database/Views/011-ExpenditureSchool.sql), [006-IncomeSchool.sql](../../core-infrastructure/src/db/Core.Database/Views/006-IncomeSchool.sql), [008-CensusSchool.sql](../../core-infrastructure/src/db/Core.Database/Views/008-CensusSchool.sql), and [004-BalanceSchool.sql](../../core-infrastructure/src/db/Core.Database/Views/004-BalanceSchool.sql):

- **Layer 1** computed up to 42 ratios using `IIF(TotalPupils > 0.0, Col / TotalPupils, NULL)`.
- **Layer 2 (`Normalised`)** wrapped every Layer 1 alias in `IIF(Col IS NULL OR Col <= 0.0, NULL, Col)`.

When SQL Server inlined Layer 2 into Layer 3 (`ComparatorAvg` or `NationalAve`), `IIF` expanded to `CASE` and duplicated each underlying division expression **three times per column** (~126 nested `CASE` branches and divisions per row). Similarly, Trust expenditure views ([012-ExpenditureTrust.sql](../../core-infrastructure/src/db/Core.Database/Views/012-ExpenditureTrust.sql)) layered 120 ratio calculations on top of 80 `ISNULL` and subtraction expressions in [002-TrustFinancial.sql](../../core-infrastructure/src/db/Core.Database/Views/002-TrustFinancial.sql). Because query builders in [ExpenditureQueries.cs](../../platform/src/abstractions/Platform.Sql/QueryBuilders/ExpenditureQueries.cs) issue `SELECT *`, SQL Server cannot prune unused columns across `GROUP BY` or `FULL JOIN` boundaries.

### 2. JSON Unnesting, Double Scans, and `FULL JOIN` Predicate Blocking

`VW_ExpenditureSchoolDefaultComparatorAvg*` in [013-ExpenditureSchoolComparatorSetAve.sql](../../core-infrastructure/src/db/Core.Database/Views/013-ExpenditureSchoolComparatorSetAve.sql) was the single heaviest view pattern:

- **Untyped `OPENJSON`:** `CROSS APPLY Openjson(Pupil) Comparator` (also in [009-CensusSchoolComparatorAve.sql](../../core-infrastructure/src/db/Core.Database/Views/009-CensusSchoolComparatorAve.sql), [033-IncomeSchoolComparatorAve.sql](../../core-infrastructure/src/db/Core.Database/Views/033-IncomeSchoolComparatorAve.sql), and [035-BalanceSchoolComparatorAve.sql](../../core-infrastructure/src/db/Core.Database/Views/035-BalanceSchoolComparatorAve.sql)) lacked a `WITH (...)` schema clause, returning `Comparator.value` as `NVARCHAR(MAX)`. Joining `NVARCHAR(MAX)` to `URN NVARCHAR(6)` forced implicit conversions (`CONVERT_IMPLICIT(nvarchar(max), f.URN)`), blocked clean index seeks, gave fixed 50-row cardinality guesses, and inflated memory grants (assuming ~2 KB+ per row).
- **`FULL JOIN` blocking predicate pushdown:** `pupilAvg` and `buildingAvg` each scanned `ComparatorSet`, unnested JSON, joined the normalised view, and ran `GROUP BY s.URN, s.RunId`, before joining via `FULL JOIN buildingAvg b ON p.URN = b.URN AND p.RunId = b.RunId` while projecting `p.URN, p.RunId`. When `Platform.Sql` appended `WHERE URN = @URN` (which bound to `p.URN`), SQL Server simplified `FULL JOIN` to `LEFT JOIN`, leaving `buildingAvg` unpushed to unnest and aggregate **all ~22,000 schools across all years** before discarding everything except `@URN`.

### 3. Non-SARGable `RunId` Type Mismatch (`INT` vs `NVARCHAR(50)`)

Every core fact table (`Financial`, `NonFinancial`, `TrustFinancial`, `ComparatorSet`, `MetricRAG`, `LocalAuthorityFinancial`) defines `RunId` as `NVARCHAR(50)` with clustered primary key `(RunType, RunId, URN/CompanyNumber/LaCode)` because custom pipeline runs store non-integer string identifiers in `RunId`.

However, `PlatformQuery.WhereRunIdBetween(int start, int end)` in [PlatformQuery.cs](../../platform/src/abstractions/Platform.Sql/QueryBuilders/PlatformQuery.cs) bound `@StartYear` and `@EndYear` as `INT` (and [018-LocalAuthorityFinancial.sql](../../core-infrastructure/src/db/Core.Database/Views/018-LocalAuthorityFinancial.sql) compared `RunId` to `Value - 1`, which also evaluated to `INT`). Because `INT` has higher data type precedence than `NVARCHAR` in SQL Server, the engine rewrote the predicate to:

```sql
CONVERT_IMPLICIT(int, [RunId], 0) BETWEEN @StartYear AND @EndYear
```

This made `RunId` **non-SARGable** on the clustered primary key `(RunType, RunId, ...)` across every historical query, and risked conversion failures if custom GUID `RunId` rows were evaluated prior to filtering `RunType = 'default'`.

### 4. Premature Joins, Multi-CTE Fan-Out, and Unpushed `GROUP BY`s

- **Premature joins in Depth-4 views:** [030-SchoolsFinancialSummary.sql](../../core-infrastructure/src/db/Core.Database/Views/030-SchoolsFinancialSummary.sql), [031-SchoolsWorkforceSummary.sql](../../core-infrastructure/src/db/Core.Database/Views/031-SchoolsWorkforceSummary.sql), and [032-SchoolSeniorLeadership.sql](../../core-infrastructure/src/db/Core.Database/Views/032-SchoolSeniorLeadership.sql) joined `School` at Layer 1 before filtering `RunType` at Layer 3 and `RunId` at Layer 4.
- **Accidental `INNER JOIN` via `LEFT JOIN ... WHERE`:** Views such as `VW_ExpenditureSchoolDefaultCurrent*` ([011-ExpenditureSchool.sql](../../core-infrastructure/src/db/Core.Database/Views/011-ExpenditureSchool.sql)) and `VW_CensusSchoolDefaultCurrent*` ([008-CensusSchool.sql](../../core-infrastructure/src/db/Core.Database/Views/008-CensusSchool.sql)) wrote `FROM School s LEFT JOIN c ON c.URN = s.URN WHERE c.RunId = (...)`, forcing the optimiser to simplify null-rejected outer joins on every compile.
- **Repeated scans in characteristic and summary views:**
  - `SchoolCharacteristic` ([145-AlterSchoolCharacteristicAddAttainment8.sql](../../core-infrastructure/src/db/Core.Database/Scripts/145-AlterSchoolCharacteristicAddAttainment8.sql)) joined `School` to four sub-views (`SchoolsInTrust`, `CurrentDefaultNonFinancial`, `CurrentDefaultFinancial`, `CurrentDefaultLocalAuthorityNonFinancial`), executing three separate `Parameters` subqueries and grouping `School` by `TrustCompanyNumber`.
  - `VW_TrustCharacteristics` ([016-TrustCharacteristic.sql](../../core-infrastructure/src/db/Core.Database/Views/016-TrustCharacteristic.sql)) chained six CTEs that scanned `School` three times, `Financial` twice, and `Parameters` three times, with `STRING_AGG` and `GROUP BY` behind `LEFT OUTER JOIN`s.
  - `VW_MetricRagSummaryExcludingOther` ([029-MetricRagSummary.sql](../../core-infrastructure/src/db/Core.Database/Views/029-MetricRagSummary.sql)) and `VW_ItSpendTrustDefaultActual` ([028-ItSpendTrust.sql](../../core-infrastructure/src/db/Core.Database/Views/028-ItSpendTrust.sql)) joined `School` or `Trust` and grouped across descriptive string columns *before* outer views filtered `RunId` and `Year`.

### 5. Missing Join Keys and Non-Covering Secondary Indexes

- **Missing leading PK column in LA join:** In [018-LocalAuthorityFinancial.sql](../../core-infrastructure/src/db/Core.Database/Views/018-LocalAuthorityFinancial.sql) (`PerEHCP`, `PerSENSupport`, `PerSENSupportAndEHCP`), `LocalAuthorityFinancial f` joined `LocalAuthorityNonFinancial n ON n.LaCode = f.LaCode AND f.RunId = n.RunId`, omitting `n.RunType = f.RunType`. Because `PK_LocalAuthorityNonFinancial` is `(RunType, RunId, LaCode)`, omitting `RunType` prevented a clustered index seek.
- **Non-covering secondary indexes:** `Financial_RunType_URN` ([046-RecommendedIndexes.sql](../../core-infrastructure/src/db/Core.Database/Scripts/046-RecommendedIndexes.sql)) and `Financial_FinanceType_OverallPhase` ([102-AlterFinancialTable.sql](../../core-infrastructure/src/db/Core.Database/Scripts/102-AlterFinancialTable.sql)) omit `RunId` and have no `INCLUDE` columns. For `NationalAve` queries (`GROUP BY RunId, FinanceType, OverallPhase` across 42 columns), SQL Server ignores the nonclustered index to avoid thousands of Key Lookups and scans the clustered table instead.
- **Auto-tuning disabled outside dev:** In [databases.tf](../../core-infrastructure/terraform/databases.tf), `sql-server-auto-tuning` has `count = lower(var.cip-environment) == "dev" ? 1 : 0`, so `forceLastGoodPlan` and index tuning are inactive in `test`, `pre-production`, and `production`.

### 6. Orphaned Legacy Views Cluttering Metadata

While [001-CleanUp.sql](../../core-infrastructure/src/db/Core.Database/Views/001-CleanUp.sql) dropped legacy `SchoolExpenditure*` views, **25 unused views** remain in the schema (`AARHistoryYears`, `CFRHistoryYears`, `FileIntegrity`, `SchoolBalance`, `SchoolBalanceHistoric`, `SchoolIncome`, `SchoolIncomeHistoric`, `TrustBalance`, `TrustIncome`, `TrustIncomeHistoric`, and 15 `SchoolCensus*` views from `Scripts/047` to `100`, including all six depth-5 views).

## Exploring the Solution Space

Below are six distinct approaches across the SQL, data-pipeline, caching, and infrastructure layers. They are not mutually exclusive; combining targeted SQL fixes with pre-computation yields the strongest results.

### Option 1: Flatten Views and Fix SQL / SARGability Defects In-Place

Keep the existing view names as the public contract for `Platform.Sql`, but rewrite their internals to reference base tables directly (depth 1) and fix type/join defects:

1. **Collapse `Unit` + `Normalised` algebraically:** For positive denominators (`TotalPupils > 0`), `Col / TotalPupils > 0` holds if and only if `Col > 0`. Thus a 2-layer 3x-expanded expression simplifies to a single expression with one check and one division:

   ```sql
   IIF(Col > 0.0 AND TotalPupils > 0.0, Col / TotalPupils, NULL)
   ```

   Or compute denominators once per row via `CROSS APPLY (SELECT NULLIF(TotalPupils, 0.0) AS Pupils, ...) d`.
2. **Type `OPENJSON` explicitly and eliminate `FULL JOIN`:** Use `CROSS APPLY OPENJSON(Pupil) WITH (ComparatorURN nvarchar(6) '$')` so SQL Server performs direct `nvarchar(6)` index seeks on `PK_Financial (RunType, RunId, URN)` with accurate row-size estimates. In `013-ExpenditureSchoolComparatorSetAve.sql`, scan `ComparatorSet` once (unnesting `Pupil` and `Building` with a set-type tag in a single pass) so `WHERE URN = @URN` pushes directly into `PK_ComparatorSet`.
3. **Fix `RunId` SARGability:** Change `PlatformQuery.WhereRunIdBetween` in [PlatformQuery.cs](../../platform/src/abstractions/Platform.Sql/QueryBuilders/PlatformQuery.cs) to bind `nvarchar` string parameters so SQL Server performs exact clustered index range seeks on `(RunType, RunId, URN)` with zero implicit integer conversions.
4. **Push aggregations before joins:** In `VW_MetricRagSummaryExcludingOther`, `VW_ItSpendTrustDefaultActual`, `VW_TrustCharacteristics`, and `SchoolCharacteristic`, aggregate by key (`URN` or `CompanyNumber`) and filter `RunId` first, joining `School` or `Trust` once at the outer projection, and add `n.RunType = f.RunType` in `018-LocalAuthorityFinancial.sql`.
5. **Optionally clean up unused legacy views** in [001-CleanUp.sql](../../core-infrastructure/src/db/Core.Database/Views/001-CleanUp.sql) once external reporting consumers are confirmed.

- **Pros:** Zero architectural change; transparent to `web` and `data-pipeline`; benefits both `default` and `custom` queries immediately; eliminates query compilation overhead and implicit conversions.
- **Cons:** Comparator-set averages still read ~30 comparator rows x 5 years (~150 rows) per request, and uncached national averages still scan ~22,000 rows per year.

### Option 2: Pre-Compute Materialised Tables Post-Pipeline (Best Fit for `Default` Data)

Because `default` data is immutable between pipeline runs, computing `ComparatorAve`, `NationalAve`, `MetricRagSummary`, `TrustCharacteristics`, and `SchoolCharacteristic` on every HTTP request wastes `S0` to `S2` DTUs. Instead, materialise these into physical summary tables indexed by `(URN, RunId)` or `(RunId, FinanceType, OverallPhase)`.

Existing `VW_*` views can simply become `SELECT * FROM dbo.Materialised_...`, requiring **zero changes to `Platform.Sql` or API contracts**.

Two ways to populate the materialised tables:

- **Option 2a: SQL Refresh Stored Procedure invoked by `Platform.Orchestrator`:** Define idempotent summary tables in `Scripts/` and a refresh stored procedure in `Views/` (deployed via `Core.Database`). Call that procedure from a new activity in `PipelineJobDefaultFinished` ([OrchestratorFunctions.cs](../../platform/src/apis/Platform.Orchestrator/Functions/OrchestratorFunctions.cs)) right before `RunIndexerTrigger` and `ClearCacheTrigger`.
- **Option 2b: Compute in `data-pipeline` (Python/Pandas):** Calculate comparator and national averages in Pandas while `Financial`, `NonFinancial`, and `ComparatorSet` DataFrames are already in memory, writing them via `_write_data` in [database.py](../../data-pipeline/src/pipeline/utils/database.py).

> [!TIP]
> **Option 2a vs 2b:** Option 2a keeps domain view definitions in SQL (`core-infrastructure`) and avoids duplicating view business rules in Python, while turning a 5-year comparator average query into a **5-row clustered index seek (< 1 ms, ~3 logical reads)**. Storage cost across all average/summary tables is roughly 50 to 150 MB, well within the 5 GB database cap.

- **Pros:** Order-of-magnitude latency and DTU reduction (10x to 100x faster on `ComparatorAve`, `NationalAve`, `MetricRagSummary`, and Azure Search indexer runs); works on `S0` to `S2` without upgrading Azure SQL tiers.
- **Cons:** Adds a few seconds to the end of `default` pipeline runs; local test seeding or E2E fixtures that insert directly into `Financial`/`ComparatorSet` without running the refresh step must call the refresh procedure.

### Option 3: SQL Server Indexed Views (`WITH SCHEMABINDING`)

SQL Server supports materialising views natively via `CREATE UNIQUE CLUSTERED INDEX` on a view `WITH SCHEMABINDING`. However, SQL Server imposes strict T-SQL limitations on indexed views:

- **Disallowed constructs:** `AVG()`, `MIN()`, `MAX()`, `OPENJSON`, `LEFT/RIGHT/FULL OUTER JOIN`, `UNION`, CTEs, scalar subqueries (`SELECT Value FROM Parameters`), and referencing other views.
- **Azure SQL Standard (`S0` to `S2`) caveat:** Automatic view matching by the query optimiser is an Enterprise / vCore Business Critical feature. On Standard `S0` to `S2`, queries must explicitly specify `WITH (NOEXPAND)` (though an outer non-schemabound `VW_*` can wrap `SELECT ... FROM dbo.IVW_* WITH (NOEXPAND)`).
- **Write overhead:** Every `DELETE` and `INSERT` in `data-pipeline` synchronously maintains all attached indexed views inside the ingest transaction.

Where Indexed Views **can** work in FBIT:

- `VW_MetricRagSummaryExcludingOther` (uses `INNER JOIN`, `SUM`, and can include `COUNT_BIG(*)`).
- `NationalAve` views *only if* rewritten to store `SUM(col)` and `COUNT_BIG(col)` over flattened base-table expressions, with an outer view dividing `SUM / COUNT_BIG` using `WITH (NOEXPAND)`.
- They **cannot** be used for any `ComparatorAve` (`OPENJSON`), `SchoolCharacteristic` (`LEFT JOIN`), or `TrustCharacteristics` (`STRING_AGG` / `LEFT JOIN`) views.

### Option 4: Normalise `ComparatorSet` JSON and Add Covering Indexes

If runtime aggregation is retained (instead of or alongside Option 2):

1. **Relational `ComparatorSetMember` table:** Store `(RunType, RunId, URN, SetType, ComparatorURN)` as narrow relational rows (`PK (RunType, URN, SetType, RunId, ComparatorURN)`) instead of `NVARCHAR(MAX)` JSON arrays in `ComparatorSet`. This eliminates `OPENJSON` parsing, fixes cardinality estimates, and allows pure index-to-index joins.
2. **Targeted covering indexes:**
   - Covering index on `MetricRAG`: `(RunType, RunId, SubCategory, URN) INCLUDE (Category, RAG)`.
   - Covering `(RunId, URN)` indexes on `LASchoolRiskIndicatorsHeaders` and `LASchoolRiskIndicators`.
3. **Enable Automatic Tuning (`forceLastGoodPlan`) across environments:** Extend `sql-server-auto-tuning` in [databases.tf](../../core-infrastructure/terraform/databases.tf) beyond `dev` (at least `forceLastGoodPlan = On`, while keeping index creation governed via DbUp migrations in `Scripts/`).

### Option 5: Parameterised Inline Table-Valued Functions (iTVFs) and Column Pruning

Replace multi-layer `Parameters`-joined views (`WHERE RunId = (SELECT Value FROM Parameters WHERE Name = 'CurrentYear')`) with **Inline Table-Valued Functions (iTVFs)** such as `dbo.fn_ExpenditureSchool(@RunType, @RunId, @Dimension)` or pass `@CurrentYear` directly from `Platform` (cached in memory/Redis).

Pair this with **explicit column lists** in `Platform.Sql` (instead of `SELECT *` in `ExpenditureQueries`, `IncomeQueries`, `CensusQueries`) when endpoints only require a subset of fields.

- **Pros:** SQL Server inlines iTVFs just like views (single-plan optimisation with parameter sniffing on literal/bound `@RunId`), removes repeated `Parameters` table lookups, and reduces view proliferation.
- **Cons:** Requires coordinated changes across `core-infrastructure` and `Platform.Sql` query builders, plus Azure AI Search data sources still require standard views (`VW_SchoolSummary`, `SchoolCharacteristic`, `VW_TrustSummary`, `VW_TrustCharacteristics`, `VW_LocalAuthoritySummary`).

### Option 6: Expand Distributed Redis Caching and Evaluate SQL Tier / Columnstore

`Platform.Cache` ([CacheKeyFactory.cs](../../platform/src/abstractions/Platform.Cache/CacheKeyFactory.cs)) already caches 4 `NationalAverage` history queries in Redis and invalidates `{RunId}:*` automatically via `ClearCacheTrigger` in [ActivityTriggerFunctions.cs](../../platform/src/apis/Platform.Orchestrator/Functions/ActivityTriggerFunctions.cs).

1. **Extend Redis caching:** Cache `ComparatorAve` history (`{EndYear}:expenditure:history:comparator-average:{urn}|{dimension}`), `NationalAverage` in `Platform.Api.Insight` (`IncomeService` and `BalanceService` currently miss it), `SchoolCharacteristic`, and `TrustCharacteristics`.
2. **Azure SQL Tier & Columnstore boundary:** Note that **Clustered/Nonclustered Columnstore Indexes are not supported on `S0`, `S1`, or `S2`** in Azure SQL Database (they require `S3` / 100 DTUs or vCore tiers). Scaling production from `S2` to `S3` in [variables.tf](../../core-infrastructure/terraform/variables.tf) would unlock nonclustered columnstore indexes on `Financial` and `NonFinancial` for fast analytical aggregations, at higher monthly infrastructure cost.

## Comparison of Options

| Option | Latency Gain | DTU Savings | Scope of Changes | Works on S0 to S2? | Key Trade-off |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Flatten Views & Fix SARGability** | Medium to High (2x to 10x) | Medium to High | `Views/`, `PlatformQuery.cs` | Yes | Still computes `AVG()` at read time |
| **2. Post-Pipeline Materialised Tables** | Very High (10x to 100x) | Very High | `Scripts/`, `Views/`, `Platform.Orchestrator` (or `data-pipeline`) | Yes | Slight pipeline step addition; test seeding awareness |
| **3. SQL Indexed Views (`SCHEMABINDING`)** | High (narrow subset) | Medium | `Scripts/`, `Views/` (`WITH (NOEXPAND)`) | Yes (with `NOEXPAND`) | Blocked on `AVG`, `OPENJSON`, `LEFT JOIN`, `Parameters` |
| **4. Relational `ComparatorSet` & Indexes** | High (for joins/RAG) | High | `Scripts/`, `Views/`, `data-pipeline` | Yes | Requires `data-pipeline` writer change for `ComparatorSet` |
| **5. iTVFs & Column Pruning** | Medium | Medium | `Views/`, `Platform.Sql` | Yes | Larger refactor across `Platform.Sql` query builders |
| **6. Expand Redis / Upgrade to `S3` Columnstore** | High (on cache hits) | High (repeat reads) | `Platform.Cache`, `Platform.Api.*` (or `variables.tf`) | Redis: Yes; Columnstore: `S3`+ only | Cold-cache hits still slow without Option 1 or 2; `S3` costs more |

## Implemented Changes (Phase 1 Low-Risk, High-Impact Optimisations)

To capture immediate gains without altering any API contracts, view names, column schemas, or custom pipeline run behaviour, the low-risk, high-impact optimisations from **Option 1** and **Option 4 (covering indexes)** were implemented across five stacked branches ordered from lowest risk and highest return at the base to broader view flattening at the top:

| Order | Branch Name | Base Branch | Files | Primary QA Scope |
| :--- | :--- | :--- | :--- | :--- |
| **PR 1** | `tech-debt/1-runid-string-sargability` | `main` | 7 (`platform/`) | Multi-year history endpoints (`Expenditure`, `Income`, `Balance`, `Census`, `HighNeeds`, `EHCP`, `BFR`) and custom-run string `RunId` safety |
| **PR 2** | `tech-debt/2-comparator-and-national-ave-views` | `tech-debt/1-runid-string-sargability` | 8 (`Views/`) | School comparator-set average and national average historical charts across Expenditure, Income, Balance, and Workforce |
| **PR 3** | `tech-debt/3-covering-indexes-and-summary-views` | `tech-debt/2-comparator-and-national-ave-views` | 10 (`Scripts/` + `Views/`) | Metric RAG summary cards, LA School Risks pagination, Trust BFR IT spend, and Azure AI Search / Characteristic lookups |
| **PR 4** | `tech-debt/4-flatten-trust-and-la-views` | `tech-debt/3-covering-indexes-and-summary-views` | 6 (`Views/`) | Trust financial/balance/income/expenditure pages and Local Authority High Needs / EHCP views |
| **PR 5** | `tech-debt/5-flatten-school-views-and-report` | `tech-debt/4-flatten-trust-and-la-views` | 9 (`Views/` + `.memory/`) | School current/custom expenditure, income, balance, workforce, IT spend, senior leadership, and summary tables |

### 1. Safe `nvarchar` `RunId` SARGability (Preserving Custom String Runs)

- **String range parameters in `Platform.Sql` and `BudgetForecastService`:** Updated `WhereRunIdBetween` in [PlatformQuery.cs](../../platform/src/abstractions/Platform.Sql/QueryBuilders/PlatformQuery.cs) and `GetBudgetForecastReturnMetricsAsync` in both [Platform.Api.Insight BudgetForecastService.cs](../../platform/src/apis/Platform.Api.Insight/Features/BudgetForecast/Services/BudgetForecastService.cs) and [Platform.Api.Trust BudgetForecastService.cs](../../platform/src/apis/Platform.Api.Trust/Features/BudgetForecast/Services/BudgetForecastService.cs) (along with unit tests) to bind `@StartYear` and `@EndYear` as invariant strings rather than integers.
- **String `RunId` arithmetic in `VW_LocalAuthorityFinancialHeadlineStatistics`:** Updated [018-LocalAuthorityFinancial.sql](../../core-infrastructure/src/db/Core.Database/Views/018-LocalAuthorityFinancial.sql) to compare `RunId` against `CAST(CAST(Value AS INT) - 1 AS NVARCHAR(50))` rather than integer `Value - 1`.
- **Custom run safety:** Eliminates `CONVERT_IMPLICIT(int, [RunId])` across all tables, unlocking clustered primary key range seeks on `(RunType, RunId, ...)` while ensuring SQL Server never attempts to cast custom pipeline string `RunId` identifiers (GUIDs) to `INT`. All `Custom` and unfiltered base views pass string `RunId` values straight through untouched.

### 2. Flattened All 200 Views in `Views/` to Depth 1

- **Single-layer base-table views:** Rewrote all nested views across [002-TrustFinancial.sql](../../core-infrastructure/src/db/Core.Database/Views/002-TrustFinancial.sql), [004-BalanceSchool.sql](../../core-infrastructure/src/db/Core.Database/Views/004-BalanceSchool.sql), [005-BalanceTrust.sql](../../core-infrastructure/src/db/Core.Database/Views/005-BalanceTrust.sql), [006-IncomeSchool.sql](../../core-infrastructure/src/db/Core.Database/Views/006-IncomeSchool.sql), [007-IncomeTrust.sql](../../core-infrastructure/src/db/Core.Database/Views/007-IncomeTrust.sql), [008-CensusSchool.sql](../../core-infrastructure/src/db/Core.Database/Views/008-CensusSchool.sql), [010-CensusSchoolNationalAve.sql](../../core-infrastructure/src/db/Core.Database/Views/010-CensusSchoolNationalAve.sql), [011-ExpenditureSchool.sql](../../core-infrastructure/src/db/Core.Database/Views/011-ExpenditureSchool.sql), [012-ExpenditureTrust.sql](../../core-infrastructure/src/db/Core.Database/Views/012-ExpenditureTrust.sql), [014-ExpenditureSchoolNationalAve.sql](../../core-infrastructure/src/db/Core.Database/Views/014-ExpenditureSchoolNationalAve.sql), [018-LocalAuthorityFinancial.sql](../../core-infrastructure/src/db/Core.Database/Views/018-LocalAuthorityFinancial.sql), [019-LocalAuthorityNonFinancial.sql](../../core-infrastructure/src/db/Core.Database/Views/019-LocalAuthorityNonFinancial.sql), [026-ItSpendSchool.sql](../../core-infrastructure/src/db/Core.Database/Views/026-ItSpendSchool.sql), [030-SchoolsFinancialSummary.sql](../../core-infrastructure/src/db/Core.Database/Views/030-SchoolsFinancialSummary.sql), [031-SchoolsWorkforceSummary.sql](../../core-infrastructure/src/db/Core.Database/Views/031-SchoolsWorkforceSummary.sql), [032-SchoolSeniorLeadership.sql](../../core-infrastructure/src/db/Core.Database/Views/032-SchoolSeniorLeadership.sql), [034-IncomeSchoolNationalAve.sql](../../core-infrastructure/src/db/Core.Database/Views/034-IncomeSchoolNationalAve.sql), [036-BalanceSchoolNationalAve.sql](../../core-infrastructure/src/db/Core.Database/Views/036-BalanceSchoolNationalAve.sql), [037-LASchoolRisks.sql](../../core-infrastructure/src/db/Core.Database/Views/037-LASchoolRisks.sql), and [038-LASchoolRiskMetrics.sql](../../core-infrastructure/src/db/Core.Database/Views/038-LASchoolRiskMetrics.sql) to query base tables directly at depth 1.
- **Single-evaluation expressions:** Replaced 3x nested `IIF` normalisation chains with single positivity/division checks, removed 150-column `VW_TrustFinancialDefault` expansions from Trust balance, income, and summary views, and added the missing `n.RunType = f.RunType` primary-key join predicate on `LocalAuthorityNonFinancial` in [018-LocalAuthorityFinancial.sql](../../core-infrastructure/src/db/Core.Database/Views/018-LocalAuthorityFinancial.sql).

### 3. Single-Pass Comparator JSON Joins and Summary/Characteristic Views

- **Typed `OPENJSON` and `FULL JOIN` removal:** Updated [009-CensusSchoolComparatorAve.sql](../../core-infrastructure/src/db/Core.Database/Views/009-CensusSchoolComparatorAve.sql), [013-ExpenditureSchoolComparatorSetAve.sql](../../core-infrastructure/src/db/Core.Database/Views/013-ExpenditureSchoolComparatorSetAve.sql), [033-IncomeSchoolComparatorAve.sql](../../core-infrastructure/src/db/Core.Database/Views/033-IncomeSchoolComparatorAve.sql), and [035-BalanceSchoolComparatorAve.sql](../../core-infrastructure/src/db/Core.Database/Views/035-BalanceSchoolComparatorAve.sql) to use `WITH (ComparatorURN nvarchar(6) '$')` so SQL Server performs direct `nvarchar(6)` clustered PK seeks without `NVARCHAR(MAX)` implicit conversions. Rewrote `013-ExpenditureSchoolComparatorSetAve.sql` to unnest `Pupil` and `Building` in a single pass over `ComparatorSet` without `FULL JOIN`, allowing `WHERE URN = @URN` to push straight into `PK_ComparatorSet`.
- **Consolidated scans and pre-join `GROUP BY`:** Optimised [003-Years.sql](../../core-infrastructure/src/db/Core.Database/Views/003-Years.sql), [016-TrustCharacteristic.sql](../../core-infrastructure/src/db/Core.Database/Views/016-TrustCharacteristic.sql), [021-SchoolSummary.sql](../../core-infrastructure/src/db/Core.Database/Views/021-SchoolSummary.sql), [022-TrustSummary.sql](../../core-infrastructure/src/db/Core.Database/Views/022-TrustSummary.sql), [028-ItSpendTrust.sql](../../core-infrastructure/src/db/Core.Database/Views/028-ItSpendTrust.sql) (adding `RunType = 'default'` for leading PK seeks on `BudgetForecastReturn`), [029-MetricRagSummary.sql](../../core-infrastructure/src/db/Core.Database/Views/029-MetricRagSummary.sql) (grouping `MetricRAG` by `URN` before joining `School`), and [039-SchoolCharacteristic.sql](../../core-infrastructure/src/db/Core.Database/Views/039-SchoolCharacteristic.sql).

### 4. Targeted Covering Indexes

- Added [148-CreateViewPerformanceIndexes.sql](../../core-infrastructure/src/db/Core.Database/Scripts/148-CreateViewPerformanceIndexes.sql) with idempotent `IF NOT EXISTS` guards for:
  - `IX_MetricRAG_RunType_RunId_SubCategory` on `MetricRAG (RunType, RunId, SubCategory, URN) INCLUDE (Category, RAG)` to cover RAG summary counts in `URN` order for both `default` and `custom` runs.
  - `IX_LASchoolRiskIndicatorsHeaders_RunId_URN` (covering all header columns) and `IX_LASchoolRiskIndicators_RunId_URN` so current-year LA risk queries seek directly by `RunId`.

## Estimated Speedup Summary

Across a typical school or trust benchmarking page load (which executes several view queries concurrently), these changes are estimated to **reduce total database CPU and logical reads by 60% to 85% (roughly 2.5x to 6x higher overall throughput)** on Azure SQL `S0` to `S2`, while eliminating DTU queueing spikes caused by unpushed comparator-set scans and `NVARCHAR(MAX)` memory grants.

| Query Family | Representative Views | Estimated Latency Reduction | Speed Multiplier | Primary Driver of Gain |
| :--- | :--- | :--- | :--- | :--- |
| **Expenditure Comparator Averages** | [013-ExpenditureSchoolComparatorSetAve.sql](../../core-infrastructure/src/db/Core.Database/Views/013-ExpenditureSchoolComparatorSetAve.sql) | **85% to 98%** | **7x to 50x** | Replaces `FULL JOIN` over two unpushed `GROUP BY` CTEs + `NVARCHAR(MAX)` hash joins + 126 nested `CASE` expressions with a 5-row `PK_ComparatorSet` seek and ~300 typed `nvarchar(6)` PK seeks |
| **Census, Income, and Balance Comparator Averages** | [009-CensusSchoolComparatorAve.sql](../../core-infrastructure/src/db/Core.Database/Views/009-CensusSchoolComparatorAve.sql), [033-IncomeSchoolComparatorAve.sql](../../core-infrastructure/src/db/Core.Database/Views/033-IncomeSchoolComparatorAve.sql), [035-BalanceSchoolComparatorAve.sql](../../core-infrastructure/src/db/Core.Database/Views/035-BalanceSchoolComparatorAve.sql) | **75% to 95%** | **4x to 20x** | Typed `OPENJSON ... WITH (ComparatorURN nvarchar(6) '$')` removes `CONVERT_IMPLICIT(nvarchar(max), URN)`, switching full table scans/hash joins to ~150 clustered PK seeks |
| **Metric RAG Summaries** | [029-MetricRagSummary.sql](../../core-infrastructure/src/db/Core.Database/Views/029-MetricRagSummary.sql), [148-CreateViewPerformanceIndexes.sql](../../core-infrastructure/src/db/Core.Database/Scripts/148-CreateViewPerformanceIndexes.sql) | **70% to 90%** | **3x to 10x** | Covering index seeks `SubCategory = 'Total'` (~15% of rows) pre-sorted by `URN` for a Stream Aggregate, grouping before joining `School` |
| **LA School Risk Current-Year Views** | [037-LASchoolRisks.sql](../../core-infrastructure/src/db/Core.Database/Views/037-LASchoolRisks.sql), [038-LASchoolRiskMetrics.sql](../../core-infrastructure/src/db/Core.Database/Views/038-LASchoolRiskMetrics.sql) | **60% to 80%** | **2.5x to 5x** | New `(RunId, URN)` covering indexes seek `CurrentYear` directly instead of scanning all historical years under `PK (URN, RunId)` |
| **Trust, LA, and School 5-Year History** | [PlatformQuery.cs](../../platform/src/abstractions/Platform.Sql/QueryBuilders/PlatformQuery.cs), [018-LocalAuthorityFinancial.sql](../../core-infrastructure/src/db/Core.Database/Views/018-LocalAuthorityFinancial.sql), [028-ItSpendTrust.sql](../../core-infrastructure/src/db/Core.Database/Views/028-ItSpendTrust.sql) | **40% to 75%** | **1.7x to 4x** | String `@StartYear`/`@EndYear` removes `CONVERT_IMPLICIT(int, RunId)`, enabling clustered PK range seeks; adds missing `RunType` PK join keys |
| **Characteristics and Search Indexer Views** | [039-SchoolCharacteristic.sql](../../core-infrastructure/src/db/Core.Database/Views/039-SchoolCharacteristic.sql), [016-TrustCharacteristic.sql](../../core-infrastructure/src/db/Core.Database/Views/016-TrustCharacteristic.sql), [022-TrustSummary.sql](../../core-infrastructure/src/db/Core.Database/Views/022-TrustSummary.sql) | **30% to 60%** | **1.5x to 2.5x** | Halves `School`/`Financial` scans in `VW_TrustCharacteristics`, removes 150-column `VW_TrustFinancialDefault` expansion, and collapses triple `Parameters` lookups |
| **National Averages (Cold Cache)** | [014-ExpenditureSchoolNationalAve.sql](../../core-infrastructure/src/db/Core.Database/Views/014-ExpenditureSchoolNationalAve.sql), [034-IncomeSchoolNationalAve.sql](../../core-infrastructure/src/db/Core.Database/Views/034-IncomeSchoolNationalAve.sql) | **30% to 55%** | **1.4x to 2.2x** | Bounds `PK_Financial` scan strictly to the 5 requested default years and cuts per-row `CASE`/division CPU by ~65% (still scans ~22k schools per year when uncached) |
| **Single-Entity Current-Year Point Reads** | `VW_*DefaultCurrent*` (`WHERE URN = @URN`) | **10% to 25%** | **1.1x to 1.3x** | Already fast (~2 to 10 ms PK seeks); savings come mainly from lower query compilation overhead and removing outer-join simplification |

To measure exact before-and-after logical reads and CPU time against a populated local or test database, run:

```sql
SET STATISTICS IO, TIME ON;

SELECT *
FROM VW_ExpenditureSchoolDefaultComparatorAvgPerUnit
WHERE URN = N'100001'
  AND RunId BETWEEN N'2020' AND N'2024';
```

## Future Phases (Optional)

1. **Post-Pipeline Materialisation for Aggregations (Option 2a):** Materialise `ComparatorAve`, `NationalAve`, and `MetricRagSummary` into indexed summary tables refreshed by a SQL stored procedure called from `PipelineJobDefaultFinished` in `Platform.Orchestrator`, keeping existing `VW_*` names as zero-cost pass-through views.
2. **Relational `ComparatorSet` & Selective Caching (Options 4 & 6):** If custom comparator sets or ad-hoc queries still show `OPENJSON` pressure, normalise `ComparatorSet` into a relational link table and extend `Platform.Cache` to comparator average endpoints.
