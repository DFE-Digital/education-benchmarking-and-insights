---
title: "Processing"
layout: sub-navigation
sectionKey: "Explanation"
includeInBreadcrumbs: true
eleventyNavigation:
  key: "Processing"
  parent: "Data Pipeline"
---
The data processing pipeline has the following key stages:

* Pre-processing
* Comparator set computation
* RAG computation

## High-level pipeline flow

```mermaid
flowchart TD
    subgraph AzureStorage [Azure Storage]
        raw[["Raw store"]]
        ppstore[["Pre processing store"]]
        ccstore[["Comparator set store"]]
        ragstore[["RAG store"]]
    end

    cdc[["CDC"]]
    bfr[["BFR"]]
    gias[["Schools (GIAS)"]]
    sen[["SEN"]]
    ms[["Maintained Schools master list"]]
    acad[["Academies master list"]]
    aar[["AAR"]]
    ks[["Key stage 2/4"]]
    census[["Pupil/Workforce Census"]]
    pp("Pre-Processing")
    c("Comparator Set")
    r("RAG")
    db[(Platform Database)]

    sen --> raw
    bfr --> raw
    gias --> raw
    cdc --> raw
    ms --> raw
    acad --> raw
    aar --> raw
    ks --> raw
    census --> raw

    raw -- reads from --> pp -- Saves to --> ppstore
    pp -- writes to --> db
    ppstore -- reads from --> c
    c -- Saves to --> ccstore
    c -- writes to --> db
    ccstore -- reads from --> r
    r -- Saves to --> ragstore
    r -- writes to --> db
```

## Pre-processing

The pre-processing module takes the raw data and transforms, joins and cleanses it, ready for the comparator set computation. The raw input data files are mixture of Excel workbooks and CSV's:

| Dataset                     | Input Filename                                                                                                               | Join Key(s)                   | Description                                                                                                                                                                                                                                                                                                                                                                                                                                             |
|:----------------------------|:-----------------------------------------------------------------------------------------------------------------------------|:------------------------------|:--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **GIAS**                    | gias.csv, gias_links.csv                                                                                                     | UKPRN, URN                    | General school information this actually consists of 2 files `gias.csv` and `gias_links.csv`. These files are combined to produce a dataset that represents the base school information                                                                                                                                                                                                                                                                 |
| **CDC**                     | cdc.csv                                                                                                                      | URN                           | This contains building information                                                                                                                                                                                                                                                                                                                                                                                                                      |
| **SEN**                     | sen.csv                                                                                                                      | URN                           | Contains information about the special educational characteristics of schools, including the number of pupils with a EHC Plan and with various other quantities that define the special education need charateristics of the school                                                                                                                                                                                                                     |
| **Maintained School**       | maintained_schools_master_list.csv                                                                                           | URN, UKPRN                    | This is the master list that represents the full cohort of LA maintained schools in the UK. This file also typically contains the financial data for the schools aswell.                                                                                                                                                                                                                                                                                |
| **Academies**               | academy_master_list.csv                                                                                                      | Trust UPIN, Academy UPIN, URN | This is the master list that represents the full cohort of Academies in the UK. It is worth noting that this also contains entries for trusts                                                                                                                                                                                                                                                                                                           |
| **Academy Account Returns** | ARX_CS_BenchmarkReport_YYYY.xlsx, ARX_BenchmarkReport_YYYY.xlsx, ARX_Standing_Data_YYYY.xlsx, ARX_Insights_Extract_YYYY.xlsx | Academy UPIN                  | This is the consolidated list of all Academy Account Returns financial data for the given financial year obtained from the AnM (RA_Datasets) database, where X is the version number (usually tied to the year) and YYYY is the year, e.g. AR8_Standing_Data_2023.xlsx. Access to the AnM database can be requested via a "service now" ticket. These 4 files require aggregating and processing into the AAR report file supplied in the live service. |
| **Key stage 2/4**           | ks2.xlsx, ks4.xlsx                                                                                                           | URN (schools), LEA (local authorities)        | This set of files contains progress and attainment figures for Key Stage 2 and Key Stage 4 across schools and academies.                                                                                                                                                                                                                                                                                                                                                 |
| **Pupil Census**            | census_pupils.csv                                                                                                            | URN                           | Contains the pupil census information collected during the census data collection, this data set is key for attributes like Percentage of free school meals and English as a first language                                                                                                                                                                                                                                                             |
| **Worforce Census**         | census_workforce.xlsx                                                                                                        | URN                           | Contains schools workforce information, for example the Number of teachers in a school both Headcount and Full-Time equivalent as well as other information such as Number of Vacant posts and Teacher Pupil ratios.                                                                                                                                                                                                                                    |
| **BFR**                     | BFR_SOFA_raw.csv, BFR_3Y_raw.csv                                                                                             | Trust UPIN                    | The BFR is a collection that spans the past, current and future financial years. It collects data in a format to allow for academic and financial year analysis by ESFA/DfE for more information see [here](https://www.gov.uk/guidance/academies-budget-forecast-return)                                                                                                                                                                               |

The following diagrams are a logical representation of the types of data that are derived from the raw data. Note the word logical, this isn't representative of how the actual processing flows.

**Raw/Base data processing:**

```mermaid
flowchart TD
    ppstore[["Pre processing store"]]

    subgraph raw [Raw Data]
        subgraph cdc [CDC]
            tifa_income("Total internal floor area")
            aas_balance("Age average score")
        end

        subgraph GIAS [Schools]
            gias[["Base Data"]]
            links[["Link Data"]]
            fed[["Group Data"]]

            links --> gias
            fed --> gias
        end

        subgraph AML [Academy Master List]
        end

        subgraph MS [Maintained school Master List]
        end

        subgraph aar [Academy Returns - AAR]
            trust_income("Trust Income")
            trust_balance("Trust Balance")
            acad_income("Academy Income")
            acad_balance("Academy Balance")
            cs_income("Central Services Income")
            cs_balance("Central Services Balance")
        end

        subgraph sen [SEN]
            spld("Percentage SEN")
            spld("Percentage SPLD")
            mld("Percentage MLD")
            sld("Percentage SLD")
            pmld("Percentage PMLD")
            semh("Percentage SEMH")
            slcn("Percentage SLCN")
            hi("Percentage HI")
            vi("Percentage VI")
            msi("Percentage MSI")
            pd("Percentage PD")
            asd("Percentage ASD")
            oth("Percentage OTH")
        end

        subgraph ks [Key stage 2/4 data]
            ks2[["Key stage 2"]]
            ks4[["Key stage 4"]]

            ks2prog("KS2 progress")
            ks4prog("KS4 progress")
            att8("Attainment 8")
        end

        subgraph census [Pupil/Workforce Census]
            pupil_census[["Pupil Census"]]
            wf_census[["Workforce Census"]]
        end

        subgraph bfr [Budget Forecast Returns]
            bfr_sofa[["BFR Sofa"]]
            bfr_3y[["BFR 3Y"]]
            bfr_bfr[["BFR"]]
            bfr_metrics[["BFR Metrics"]]
        end

        cdc --> ppstore
        gias --> ppstore
        AML --> ppstore
        MS --> ppstore
        aar --> ppstore
        sen --> ppstore
        ks --> ppstore
        census --> ppstore
        bfr --> ppstore
    end
```

**Trust / Academy data processing:**

```mermaid
flowchart TD
    acad_data[["Academies"]]
    trust_data[["Trusts"]]
    ppstore[["Pre processing store"]]
    result[["Academies and Trusts"]]

    subgraph raw [Raw Data]
        cdc[["CDC"]]
        gias[["Schools"]]
        sen[["SEN"]]
        ks[["Key stage 2/4"]]
        census[["Pupil/Workforce Census"]]
        aar[["AAR"]]
    end

    subgraph acad [Academy/trust Data Process]
        aml[["Academy master list"]]
        cost("Create cost series")


        cdc --joined (Academy UPIN)--> aml
        gias --joined (Academy UPIN)--> aml
        sen --joined (Academy UPIN)--> aml
        ks --joined (Academy UPIN)--> aml
        census --joined (Academy UPIN)--> aml
        aar --joined (Academy UPIN)--> aml
        aml --> cost
    end

    cost --> result
    result --split--> acad_data
    result --split--> trust_data
    trust_data ----> ppstore
    result --> ppstore
    acad_data ----> ppstore
```

**Maintained schools / Federations data processing:**

```mermaid
flowchart TD
    ms_data[["Maintained Schools"]]
    fed_data[["Federations"]]
    ppstore[["Pre processing store"]]
    result[["Maintained Schools and Federations"]]

    subgraph raw [Raw Data]
        cdc[["CDC"]]
        gias[["Schools"]]
        sen[["SEN"]]
        ks[["Key stage 2/4"]]
        census[["Pupil/Workforce Census"]]
    end

    subgraph acad [Maintained Schools/Federation Data Process]
        aml[["Maintained master list"]]
        cost("Create cost series")

        cdc --joined (URN)--> aml
        gias --joined (URN)--> aml
        sen --joined (URN)--> aml
        ks --joined (URN)--> aml
        census --joined (URN)--> aml
        aml --> cost
    end

    cost --> result
    result --split--> fed_data
    result --split--> ms_data
    ms_data ----> ppstore
    result --> ppstore
    fed_data ----> ppstore
```

## Comparator set computation

Comparator set computation (`run_comparator_sets_pipeline`) processes the pre-processed `academies` and `maintained_schools` datasets independently. Federations are already aggregated into lead maintained schools during pre-processing, and trusts do not receive school comparator sets.

Before calculation, `prepare_data` maps `"Unknown"` values in `Boarders (name)` to `"Not Boarding"`, fills missing numeric values in each comparator metric column with the column median of that school-type dataset, and sorts rows by `URN`. `ComparatorCalculator` then drops rows with missing `URN` values and deduplicates the index (keeping the first row).

For each school-type dataset, the pipeline persists the prepared data and `{prefix}_comparators.parquet` (where `{prefix}` is `academy` or `maintained_schools`) to the `comparator-sets` storage container, then serialises the `Pupil` and `Building` URN arrays to JSON in the `ComparatorSet` SQL table. In custom single-URN runs (`target_urn`), if `target_urn` is absent from a school-type dataset, an empty comparators Parquet file is written so downstream RAG loading still finds both files; when present, calculation is restricted to the `SchoolPhaseType` of `target_urn`.

### Candidate selection and priority ranking

Within each `SchoolPhaseType` group, comparator calculation distinguishes between schools eligible to **receive** comparator sets and schools eligible to appear in the **candidate peer pool**:

* **Pupil set generation**: Requires `Financial Data Present`, not `Did Not Submit`, and `Pupil Comparator Data Present`. Schools flagged with `Partial Years Present` still have comparator sets generated for them when these conditions hold.
* **Building set generation**: Requires all pupil set generation conditions plus `Building Comparator Data Present`.
* **Candidate peer pool**: Excludes schools flagged with `Partial Years Present`, excludes `Did Not Submit`, excludes the target URN itself, and requires `Pupil Comparator Data Present` (for pupil sets) or `Building Comparator Data Present` (for building sets).

To avoid allocating multi-gigabyte $O(N^2)$ pairwise distance matrices across large phases, metric columns are scaled across the **entire `SchoolPhaseType` group** (before filtering to the candidate pool, preserving exact range parity with pairwise delta-range ratios) by $\sqrt{\text{weight}} / \text{range}$. Any constant column with zero range is scaled to `0.0`.

The nearest 60 candidates (`BASE_SET_SIZE = 60`) are selected using one of three strategies:

* **Direct evaluation (small batches, small pools, or custom runs)**: For standard 3D pupil phases and all 2D building phases (`_build_euclidean_sets`), when there are at most 64 target schools (`SMALL_QUERY_THRESHOLD = 64`) or at most 62 eligible candidates (`BASE_SET_SIZE + 2`), exact Euclidean distances are computed directly and ranked stably by `(distance, phase_position)`.
* **`scipy.spatial.cKDTree` search (large standard pupil and building phases)**: A `cKDTree` is built on the scaled candidate coordinates and queried for `k = min(62, M)` neighbours (`workers = -1`). When distance ties straddle rank 60 within `1e-12` (`BOUNDARY_TIE_TOLERANCE`), `tree.query_ball_point` retrieves all boundary-tied candidates and recomputes exact distances so tie-breaking remains strictly deterministic by `(distance, phase_position)`. If all scaled coordinates are zero, the first 60 eligible candidates in phase index order are taken.
* **Blocked composite evaluation (`Special` phase pupil sets)**: Because the Special pupil distance sums two separate Euclidean norms (`pupil_dist + sen_dist`) rather than a single Euclidean norm, `_build_special_pupil_sets` evaluates targets in 256-row blocks (`SPECIAL_BLOCK_SIZE = 256`) and selects the top 60 using `np.argpartition`, `BOUNDARY_TIE_TOLERANCE`, and `np.lexsort`.

From those top 60 candidates, `_rank_priority_urns` selects up to 30 unique URNs (`FINAL_SET_SIZE = 30`) in strict deduplicated priority order:

1. The target school URN first.
2. PFI peers (`Is PFI` is true) when the target school is PFI, ordered by distance.
3. Boarding peers (`Boarders (name)` equals `"Boarding"`) when the target school is Boarding, ordered by distance and excluding already-selected URNs.
4. Same-region peers (matching `GOR (name)`), ordered by distance and excluding already-selected URNs.
5. Remaining nearest peers from other regions, ordered by distance up to 30 URNs.

A comparator set is retained only when at least one valid peer exists alongside the target school (`len(urns) > 1`); otherwise an empty array (`[]`) is stored.

### Pupil comparator sets

Non-special pupil comparator sets use three metrics from the pre-processed dataset:

* **Number of pupils** (`Number of pupils`, weight `0.5`)
* **Percentage FSM** (`Percentage Free school meals`, weight `0.4`)
* **Percentage SEN** (`Percentage SEN`, weight `0.1`, derived during pre-processing from `(EHC plan + SEN support) / Total pupils`)

The `Special` phase pupil calculation combines a base pupil component (`Number of pupils` weight `0.6`, `Percentage Free school meals` weight `0.4`) with 10 primary SEN need percentage columns in `ColumnNames.SEN_NEEDS` (each weighted `1.0`):

* **SPLD**: Specific Learning Difficulty (`Percentage Primary Need SPLD`)
* **MLD**: Moderate Learning Difficulty (`Percentage Primary Need MLD`)
* **PMLD**: Profound and Multiple Learning Difficulty (`Percentage Primary Need PMLD`)
* **SEMH**: Social, Emotional and Mental Health (`Percentage Primary Need SEMH`)
* **SLCN**: Speech, Language and Communication Needs (`Percentage Primary Need SLCN`)
* **HI**: Hearing Impairment (`Percentage Primary Need HI`)
* **MSI**: Multi-Sensory Impairment (`Percentage Primary Need MSI`)
* **PD**: Physical Disability (`Percentage Primary Need PD`)
* **ASD**: Autistic Spectrum Disorder (`Percentage Primary Need ASD`)
* **OTH**: Other Difficulty or Disability (`Percentage Primary Need OTH`)

> Note: Although `Percentage Primary Need SLD` and `Percentage Primary Need VI` are generated during SEN pre-processing for `NonFinancial` reporting, they are not included in `ColumnNames.SEN_NEEDS` for Special pupil comparator distance calculations.

```mermaid
flowchart TD
    accTitle: Pupil comparator set calculation
    accDescr: Flow for computing a pupil comparator set using cKDTree, blocked composite search, or direct evaluation

    inputs[["Academies and Maintained Schools (processed separately)"]]
    prepare["prepare_data (map Unknown boarders, median-fill numerics, sort and deduplicate URN)"]
    phase["Group by SchoolPhaseType and build target and candidate masks"]
    scale["Scale metrics by sqrt(weight) / range across full phase group"]
    standard["Large non-Special phase: cKDTree top-60 query with query_ball_point tie check"]
    special["Special phase: blocked 256-row composite distance (pupil_dist + sen_dist) and stable top-60"]
    direct["Custom target_urn, small query/pool (at most 64 targets or 62 candidates), or zero-range fallback: direct top-60"]
    rank["Deduplicated priority ranking within top 60: Target URN, PFI, Boarding, Same region, Nearest fallback"]
    retain{"At least 1 valid peer found?"}
    out_set[["Pupil Comparator Set (up to 30 URNs)"]]
    out_empty[["Empty array"]]

    inputs --> prepare --> phase --> scale
    scale -- "Large non-Special phase" --> standard --> rank
    scale -- "Special phase" --> special --> rank
    scale -- "Small batch, small pool, custom URN, or zero range" --> direct --> rank
    rank --> retain
    retain -- "Yes" --> out_set
    retain -- "No" --> out_empty
```

#### Non-special pupil distance

$$ \sqrt{0.5\left(\dfrac{\Delta Pupils}{\text{range}(Pupils)}\right)^2 + 0.4\left(\dfrac{\Delta FSM\%}{\text{range}(FSM\%)}\right)^2 + 0.1\left(\dfrac{\Delta SEN\%}{\text{range}(SEN\%)}\right)^2} $$

#### Special pupil distance

$$\begin{aligned}
pupils &= 0.6\left(\dfrac{\Delta Pupils}{\text{range}(Pupils)}\right)^2 + 0.4\left(\dfrac{\Delta FSM\%}{\text{range}(FSM\%)}\right)^2
\\
\\
sen &= \left(\dfrac{\Delta SPLD\%}{\text{range}(SPLD\%)}\right)^2 + \left(\dfrac{\Delta MLD\%}{\text{range}(MLD\%)}\right)^2 + \left(\dfrac{\Delta PMLD\%}{\text{range}(PMLD\%)}\right)^2
\\
&+ \left(\dfrac{\Delta SEMH\%}{\text{range}(SEMH\%)}\right)^2 + \left(\dfrac{\Delta SLCN\%}{\text{range}(SLCN\%)}\right)^2 + \left(\dfrac{\Delta HI\%}{\text{range}(HI\%)}\right)^2
\\
&+ \left(\dfrac{\Delta MSI\%}{\text{range}(MSI\%)}\right)^2 + \left(\dfrac{\Delta PD\%}{\text{range}(PD\%)}\right)^2 + \left(\dfrac{\Delta ASD\%}{\text{range}(ASD\%)}\right)^2
\\
&+ \left(\dfrac{\Delta OTH\%}{\text{range}(OTH\%)}\right)^2
\\
\\
result &= \sqrt{pupils} + \sqrt{sen}
\end{aligned}$$

### Building comparator sets

Building comparator sets use two attributes from the pre-processed dataset across all school phases:

* **GIFA** (`Total Internal Floor Area`, weight `0.8`): Sum of the internal floor areas of the buildings in the school.
* **Age Average Score** (`Age Average Score`, weight `0.2`): Area-weighted building age score summed across blocks during CDC pre-processing, $\sum \text{ProportionArea} \times (\text{Year} - \text{IndicativeAge})$.

```mermaid
flowchart TD
    accTitle: Building comparator set calculation
    accDescr: Flow for computing a building comparator set using 2D cKDTree or direct evaluation

    inputs[["Academies and Maintained Schools (processed separately)"]]
    prepare["prepare_data (map Unknown boarders, median-fill numerics, sort and deduplicate URN)"]
    phase["Group by SchoolPhaseType and build target and candidate masks"]
    scale["Scale 2D coordinates (GIFA, Age Average Score) across full phase group"]
    kdtree["Large phase: cKDTree top-60 query with query_ball_point tie check"]
    direct["Custom target_urn, small query/pool (at most 64 targets or 62 candidates), or zero-range fallback: direct top-60"]
    rank["Deduplicated priority ranking within top 60: Target URN, PFI, Boarding, Same region, Nearest fallback"]
    retain{"At least 1 valid peer found?"}
    out_set[["Building Comparator Set (up to 30 URNs)"]]
    out_empty[["Empty array"]]

    inputs --> prepare --> phase --> scale
    scale -- "Large phase" --> kdtree --> rank
    scale -- "Small batch, small pool, custom URN, or zero range" --> direct --> rank
    rank --> retain
    retain -- "Yes" --> out_set
    retain -- "No" --> out_empty
```

#### Building distance

$$ \sqrt{0.8\left(\dfrac{\Delta GIFA}{\text{range}(GIFA)}\right)^2 + 0.2\left(\dfrac{\Delta AgeAverageScore}{\text{range}(AgeAverageScore)}\right)^2} $$

## RAG Calculation

Once the comparator set has been computed, we can move on to calculate the RAG and metrics for a target school in the comparator set.

A RAG calculation maps the school spend in a given [cost category](https://educationgovuk.sharepoint.com.mcas.ms/:w:/r/sites/DfEFinancialBenchmarking/_layouts/15/Doc.aspx?sourcedoc=%7B622FB0F9-7CB1-445A-8FFA-664F8857F036%7D&file=Benchmarking%20cost%20categories%20and%20sub-categories.docx&action=default&mobileredirect=true&DefaultItemOpen=1) to a Red/Amber/Green status based on which decile that schools spend sits within, for that cost category. A further breakdown of the RAG requirements can be found in the [RAG Rating and methodology document](https://educationgovuk.sharepoint.com.mcas.ms/:w:/r/sites/DfEFinancialBenchmarking/_layouts/15/Doc.aspx?sourcedoc=%7BF41024D4-0C39-4337-BCBC-73E33118CA28%7D&file=RAG%20Rating%20methodology.docx&action=default&mobileredirect=true&DefaultItemOpen=1%3Fweb%3D1)

A RAG record consists of the following attributes:

| Attribute       | Description                                                                                                                                                                                                                                                                                  |
|:----------------|:---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| URN             | The unique identifier attached to a school/establishment                                                                                                                                                                                                                                     |
| Category        | The top level cost category                                                                                                                                                                                                                                                                  |
| Sub-Category    | The child level cost category                                                                                                                                                                                                                                                                |
| Value           | The `per-unit` value of the total spend for that school. The per-unit spend depends on the type of cost category. If the cost category has a pupil basis then the cost is divided by the `Number of Pupils`. If it is a building basis then it is divided by the `Total Internal Floor Area` |
| Median          | The median value of the costs within the comparator set                                                                                                                                                                                                                                      |
| Diff Median     | The difference in the current cost for the target school versus the *Median*                                                                                                                                                                                                                 |
| Percentage Diff | The percentage difference between the *median* spend for schools in the comparator set and the current school                                                                                                                                                                                |
| Percentile      | The percentile that the current spend for the cost category sits within in the current comparator set                                                                                                                                                                                        |
| Decile          | The decile that the current spend for the cost category sits within in the current comparator set                                                                                                                                                                                            |
| RAG             | The RAG rating given by the school based off the current comparator set.                                                                                                                                                                                                                     |

**Mapping RAG status:**

The mapping of the decile to RAG statuses depends on whether the target school has a set of *close comparators* or not. A close comparator is a comparator school that fits with in the following criteria:

**Pupil Based RAG**

* **Number of Pupils** within 25%
* **Percentage Free School Meals** within 5%
* **Percentage SEN** within 10%

**Building Based RAG**

* **Total Internal Floor Area** within 10%
* **Age Average Score** within 20%

If there are more than 10 close comparators then a distinct RAG mapping is used `{OfstedRating}_10`, otherwise we use the Ofsted rating to choose the RAG mapping that is required.

The currently configured mappings can be found [here](https://github.com/DFE-Digital/education-benchmarking-and-insights/blob/188b00c31ca9041d78b63152cc0d96af9f287b09/data-pipeline/src/pipeline/config.py#L128)

## Storing the calculations

Once all of the processing is complete the data is stored in the platform database so that it is available to query from reporting engines and the FBIT front end. The schema for this data consists of the following tables

> Note: The RunType, RunID are metadata fields that allow the front end and other tools to identify which pipeline run that the data has been derived from.

```mermaid
classDiagram
direction BT
class ComparatorSet {
   nvarchar(max) Pupil
   nvarchar(max) Building
   nvarchar(50) RunType
   nvarchar(50) RunId
   nvarchar(6) URN
}
class FinancialPlan {
   nvarchar(max) Input
   nvarchar(max) DeploymentPlan
   datetimeoffset Created
   nvarchar(255) CreatedBy
   datetimeoffset UpdatedAt
   nvarchar(255) UpdatedBy
   bit IsComplete
   int Version
   nvarchar(6) URN
   smallint Year
}
class LocalAuthority {
   nvarchar(100) Name
   nvarchar(3) Code
}
class MetricRAG {
   decimal(18) Value
   decimal(18) Median
   decimal(18) DiffMedian
   decimal(18) PercentDiff
   decimal(18) Percentile
   decimal(18) Decile
   nvarchar(10) RAG
   nvarchar(50) RunType
   nvarchar(50) RunId
   nvarchar(6) URN
   nvarchar(50) Category
   nvarchar(50) SubCategory
}
class School {
   nvarchar(255) SchoolName
   nvarchar(8) TrustCompanyNumber
   nvarchar(255) TrustName
   nvarchar(6) FederationLeadURN
   nvarchar(255) FederationLeadName
   nvarchar(3) LACode
   nvarchar(100) LAName
   nvarchar(10) LondonWeighting
   nvarchar(10) FinanceType
   nvarchar(50) OverallPhase
   nvarchar(50) SchoolType
   bit HasSixthForm
   bit HasNursery
   bit IsPFISchool
   date OfstedDate
   nvarchar(20) OfstedDescription
   nvarchar(20) Telephone
   nvarchar(255) Website
   nvarchar(255) ContactEmail
   nvarchar(255) HeadteacherName
   nvarchar(255) HeadteacherEmail
   nvarchar(6) URN
}
class Trust {
   nvarchar(255) TrustName
   nvarchar(255) CFOName
   nvarchar(255) CFOEmail
   date OpenDate
   nvarchar(50) UID
   nvarchar(8) CompanyNumber
}
class TrustHistory {
   nvarchar(8) CompanyNumber
   date EventDate
   nvarchar(100) EventName
   smallint AcademicYear
   nvarchar(6) SchoolURN
   nvarchar(255) SchoolName
   int Id
}
class UserDefinedComparatorSet {
   nvarchar(max) Set
   nvarchar(50) RunType
   nvarchar(50) RunId
   nvarchar(6) URN
}
```
