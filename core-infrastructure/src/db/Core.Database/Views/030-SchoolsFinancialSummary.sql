DROP VIEW IF EXISTS VW_SchoolsFinancialSummaryActual
GO

CREATE VIEW VW_SchoolsFinancialSummaryActual
AS
SELECT f.RunType,
       f.RunId,
       f.URN,
       f.PeriodCoveredByReturn,
       f.TotalExpenditure,
       f.TotalIncome,
       f.TotalPupils,
       f.TotalTeachingSupportStaffCosts,
       f.RevenueReserve,
       f.FinanceType,
       f.OverallPhase,
       s.SchoolName,
       s.LACode,
       s.TrustCompanyNumber,
       s.NurseryProvision,
       s.SpecialClassProvision,
       s.SixthFormProvision
FROM Financial f
         LEFT JOIN School s ON f.URN = s.URN
-- exclude non-lead federation schools
WHERE s.FederationLeadURN = s.URN -- federation lead
   OR s.FederationLeadURN IS NULL -- not federated
GO

DROP VIEW IF EXISTS VW_SchoolsFinancialSummaryPerUnit
GO

CREATE VIEW VW_SchoolsFinancialSummaryPerUnit
AS
SELECT f.RunType,
       f.RunId,
       f.URN,
       f.TotalPupils,
       IIF(f.TotalPupils > 0.0, f.TotalExpenditure / f.TotalPupils, NULL)               AS TotalExpenditure,
       IIF(f.TotalPupils > 0.0, f.TotalTeachingSupportStaffCosts / f.TotalPupils, NULL) AS TotalTeachingSupportStaffCosts,
       IIF(f.TotalPupils > 0.0, f.RevenueReserve / f.TotalPupils, NULL)                 AS RevenueReserve,
       f.PeriodCoveredByReturn,
       f.FinanceType,
       f.OverallPhase,
       s.SchoolName,
       s.LACode,
       s.TrustCompanyNumber,
       s.NurseryProvision,
       s.SpecialClassProvision,
       s.SixthFormProvision
FROM Financial f
         LEFT JOIN School s ON f.URN = s.URN
WHERE s.FederationLeadURN = s.URN
   OR s.FederationLeadURN IS NULL
GO

DROP VIEW IF EXISTS VW_SchoolsFinancialSummaryPercentExpenditure
GO

CREATE VIEW VW_SchoolsFinancialSummaryPercentExpenditure
AS
SELECT f.RunType,
       f.RunId,
       f.URN,
       f.TotalPupils,
       IIF(f.TotalExpenditure > 0.0, (f.TotalExpenditure / f.TotalExpenditure) * 100, NULL)               AS TotalExpenditure,
       IIF(f.TotalExpenditure > 0.0, (f.TotalTeachingSupportStaffCosts / f.TotalExpenditure) * 100, NULL) AS TotalTeachingSupportStaffCosts,
       IIF(f.TotalExpenditure > 0.0, (f.RevenueReserve / f.TotalExpenditure) * 100, NULL)                 AS RevenueReserve,
       f.PeriodCoveredByReturn,
       f.FinanceType,
       f.OverallPhase,
       s.SchoolName,
       s.LACode,
       s.TrustCompanyNumber,
       s.NurseryProvision,
       s.SpecialClassProvision,
       s.SixthFormProvision
FROM Financial f
         LEFT JOIN School s ON f.URN = s.URN
WHERE s.FederationLeadURN = s.URN
   OR s.FederationLeadURN IS NULL
GO

DROP VIEW IF EXISTS VW_SchoolsFinancialSummaryPercentIncome
GO

CREATE VIEW VW_SchoolsFinancialSummaryPercentIncome
AS
SELECT f.RunType,
       f.RunId,
       f.URN,
       f.TotalPupils,
       IIF(f.TotalIncome > 0.0, (f.TotalExpenditure / f.TotalIncome) * 100, NULL)               AS TotalExpenditure,
       IIF(f.TotalIncome > 0.0, (f.TotalTeachingSupportStaffCosts / f.TotalIncome) * 100, NULL) AS TotalTeachingSupportStaffCosts,
       IIF(f.TotalIncome > 0.0, (f.RevenueReserve / f.TotalIncome) * 100, NULL)                 AS RevenueReserve,
       f.PeriodCoveredByReturn,
       f.FinanceType,
       f.OverallPhase,
       s.SchoolName,
       s.LACode,
       s.TrustCompanyNumber,
       s.NurseryProvision,
       s.SpecialClassProvision,
       s.SixthFormProvision
FROM Financial f
         LEFT JOIN School s ON f.URN = s.URN
WHERE s.FederationLeadURN = s.URN
   OR s.FederationLeadURN IS NULL
GO

DROP VIEW IF EXISTS VW_SchoolsFinancialSummaryDefaultActual
GO

CREATE VIEW VW_SchoolsFinancialSummaryDefaultActual AS
SELECT f.RunId,
       f.URN,
       f.TotalPupils,
       f.TotalExpenditure,
       f.TotalTeachingSupportStaffCosts,
       f.RevenueReserve,
       f.PeriodCoveredByReturn,
       f.FinanceType,
       f.OverallPhase,
       s.SchoolName,
       s.LACode,
       s.TrustCompanyNumber,
       s.NurseryProvision,
       s.SpecialClassProvision,
       s.SixthFormProvision
FROM Financial f
         LEFT JOIN School s ON f.URN = s.URN
WHERE f.RunType = 'default'
  AND (s.FederationLeadURN = s.URN OR s.FederationLeadURN IS NULL)
GO

DROP VIEW IF EXISTS VW_SchoolsFinancialSummaryDefaultPerUnit
GO

CREATE VIEW VW_SchoolsFinancialSummaryDefaultPerUnit AS
SELECT f.RunId,
       f.URN,
       f.TotalPupils,
       IIF(f.TotalPupils > 0.0, f.TotalExpenditure / f.TotalPupils, NULL)               AS TotalExpenditure,
       IIF(f.TotalPupils > 0.0, f.TotalTeachingSupportStaffCosts / f.TotalPupils, NULL) AS TotalTeachingSupportStaffCosts,
       IIF(f.TotalPupils > 0.0, f.RevenueReserve / f.TotalPupils, NULL)                 AS RevenueReserve,
       f.PeriodCoveredByReturn,
       f.FinanceType,
       f.OverallPhase,
       s.SchoolName,
       s.LACode,
       s.TrustCompanyNumber,
       s.NurseryProvision,
       s.SpecialClassProvision,
       s.SixthFormProvision
FROM Financial f
         LEFT JOIN School s ON f.URN = s.URN
WHERE f.RunType = 'default'
  AND (s.FederationLeadURN = s.URN OR s.FederationLeadURN IS NULL)
GO

DROP VIEW IF EXISTS VW_SchoolsFinancialSummaryDefaultPercentExpenditure
GO

CREATE VIEW VW_SchoolsFinancialSummaryDefaultPercentExpenditure AS
SELECT f.RunId,
       f.URN,
       f.TotalPupils,
       IIF(f.TotalExpenditure > 0.0, (f.TotalExpenditure / f.TotalExpenditure) * 100, NULL)               AS TotalExpenditure,
       IIF(f.TotalExpenditure > 0.0, (f.TotalTeachingSupportStaffCosts / f.TotalExpenditure) * 100, NULL) AS TotalTeachingSupportStaffCosts,
       IIF(f.TotalExpenditure > 0.0, (f.RevenueReserve / f.TotalExpenditure) * 100, NULL)                 AS RevenueReserve,
       f.PeriodCoveredByReturn,
       f.FinanceType,
       f.OverallPhase,
       s.SchoolName,
       s.LACode,
       s.TrustCompanyNumber,
       s.NurseryProvision,
       s.SpecialClassProvision,
       s.SixthFormProvision
FROM Financial f
         LEFT JOIN School s ON f.URN = s.URN
WHERE f.RunType = 'default'
  AND (s.FederationLeadURN = s.URN OR s.FederationLeadURN IS NULL)
GO

DROP VIEW IF EXISTS VW_SchoolsFinancialSummaryDefaultPercentIncome
GO

CREATE VIEW VW_SchoolsFinancialSummaryDefaultPercentIncome AS
SELECT f.RunId,
       f.URN,
       f.TotalPupils,
       IIF(f.TotalIncome > 0.0, (f.TotalExpenditure / f.TotalIncome) * 100, NULL)               AS TotalExpenditure,
       IIF(f.TotalIncome > 0.0, (f.TotalTeachingSupportStaffCosts / f.TotalIncome) * 100, NULL) AS TotalTeachingSupportStaffCosts,
       IIF(f.TotalIncome > 0.0, (f.RevenueReserve / f.TotalIncome) * 100, NULL)                 AS RevenueReserve,
       f.PeriodCoveredByReturn,
       f.FinanceType,
       f.OverallPhase,
       s.SchoolName,
       s.LACode,
       s.TrustCompanyNumber,
       s.NurseryProvision,
       s.SpecialClassProvision,
       s.SixthFormProvision
FROM Financial f
         LEFT JOIN School s ON f.URN = s.URN
WHERE f.RunType = 'default'
  AND (s.FederationLeadURN = s.URN OR s.FederationLeadURN IS NULL)
GO

DROP VIEW IF EXISTS VW_SchoolsFinancialSummaryDefaultCurrentActual
GO

CREATE VIEW VW_SchoolsFinancialSummaryDefaultCurrentActual AS
SELECT f.URN,
       f.TotalPupils,
       f.TotalExpenditure,
       f.TotalTeachingSupportStaffCosts,
       f.RevenueReserve,
       f.PeriodCoveredByReturn,
       f.FinanceType,
       f.OverallPhase,
       s.SchoolName,
       s.LACode,
       s.TrustCompanyNumber,
       s.NurseryProvision,
       s.SpecialClassProvision,
       s.SixthFormProvision
FROM Financial f
         LEFT JOIN School s ON f.URN = s.URN
WHERE f.RunType = 'default'
  AND f.RunId = (SELECT Value FROM Parameters WHERE Name = 'CurrentYear')
  AND (s.FederationLeadURN = s.URN OR s.FederationLeadURN IS NULL)
GO

DROP VIEW IF EXISTS VW_SchoolsFinancialSummaryDefaultCurrentPerUnit
GO

CREATE VIEW VW_SchoolsFinancialSummaryDefaultCurrentPerUnit AS
SELECT f.URN,
       f.TotalPupils,
       IIF(f.TotalPupils > 0.0, f.TotalExpenditure / f.TotalPupils, NULL)               AS TotalExpenditure,
       IIF(f.TotalPupils > 0.0, f.TotalTeachingSupportStaffCosts / f.TotalPupils, NULL) AS TotalTeachingSupportStaffCosts,
       IIF(f.TotalPupils > 0.0, f.RevenueReserve / f.TotalPupils, NULL)                 AS RevenueReserve,
       f.PeriodCoveredByReturn,
       f.FinanceType,
       f.OverallPhase,
       s.SchoolName,
       s.LACode,
       s.TrustCompanyNumber,
       s.NurseryProvision,
       s.SpecialClassProvision,
       s.SixthFormProvision
FROM Financial f
         LEFT JOIN School s ON f.URN = s.URN
WHERE f.RunType = 'default'
  AND f.RunId = (SELECT Value FROM Parameters WHERE Name = 'CurrentYear')
  AND (s.FederationLeadURN = s.URN OR s.FederationLeadURN IS NULL)
GO

DROP VIEW IF EXISTS VW_SchoolsFinancialSummaryDefaultCurrentPercentExpenditure
GO

CREATE VIEW VW_SchoolsFinancialSummaryDefaultCurrentPercentExpenditure AS
SELECT f.URN,
       f.TotalPupils,
       IIF(f.TotalExpenditure > 0.0, (f.TotalExpenditure / f.TotalExpenditure) * 100, NULL)               AS TotalExpenditure,
       IIF(f.TotalExpenditure > 0.0, (f.TotalTeachingSupportStaffCosts / f.TotalExpenditure) * 100, NULL) AS TotalTeachingSupportStaffCosts,
       IIF(f.TotalExpenditure > 0.0, (f.RevenueReserve / f.TotalExpenditure) * 100, NULL)                 AS RevenueReserve,
       f.PeriodCoveredByReturn,
       f.FinanceType,
       f.OverallPhase,
       s.SchoolName,
       s.LACode,
       s.TrustCompanyNumber,
       s.NurseryProvision,
       s.SpecialClassProvision,
       s.SixthFormProvision
FROM Financial f
         LEFT JOIN School s ON f.URN = s.URN
WHERE f.RunType = 'default'
  AND f.RunId = (SELECT Value FROM Parameters WHERE Name = 'CurrentYear')
  AND (s.FederationLeadURN = s.URN OR s.FederationLeadURN IS NULL)
GO

DROP VIEW IF EXISTS VW_SchoolsFinancialSummaryDefaultCurrentPercentIncome
GO

CREATE VIEW VW_SchoolsFinancialSummaryDefaultCurrentPercentIncome AS
SELECT f.URN,
       f.TotalPupils,
       IIF(f.TotalIncome > 0.0, (f.TotalExpenditure / f.TotalIncome) * 100, NULL)               AS TotalExpenditure,
       IIF(f.TotalIncome > 0.0, (f.TotalTeachingSupportStaffCosts / f.TotalIncome) * 100, NULL) AS TotalTeachingSupportStaffCosts,
       IIF(f.TotalIncome > 0.0, (f.RevenueReserve / f.TotalIncome) * 100, NULL)                 AS RevenueReserve,
       f.PeriodCoveredByReturn,
       f.FinanceType,
       f.OverallPhase,
       s.SchoolName,
       s.LACode,
       s.TrustCompanyNumber,
       s.NurseryProvision,
       s.SpecialClassProvision,
       s.SixthFormProvision
FROM Financial f
         LEFT JOIN School s ON f.URN = s.URN
WHERE f.RunType = 'default'
  AND f.RunId = (SELECT Value FROM Parameters WHERE Name = 'CurrentYear')
  AND (s.FederationLeadURN = s.URN OR s.FederationLeadURN IS NULL)
GO
