DROP VIEW IF EXISTS VW_SchoolsWorkforceSummaryActual
GO

CREATE VIEW VW_SchoolsWorkforceSummaryActual
AS
SELECT n.RunType,
       n.RunId,
       n.URN,
       n.TotalPupils,
       n.FinanceType,
       n.OverallPhase,
       IIF(n.TeachersFTE > 0.0, (n.TotalPupils / n.TeachersFTE), NULL) AS PupilTeacherRatio,
       n.EHCPlan,
       n.SENSupport,
       s.SchoolName,
       s.LACode,
       s.TrustCompanyNumber,
       s.NurseryProvision,
       s.SpecialClassProvision,
       s.SixthFormProvision
FROM NonFinancial n
         LEFT JOIN School s ON n.URN = s.URN
-- exclude non-lead federation schools
WHERE s.FederationLeadURN = s.URN -- federation lead
   OR s.FederationLeadURN IS NULL -- not federated
GO

DROP VIEW IF EXISTS VW_SchoolsWorkforceSummaryPercentPupil
GO

CREATE VIEW VW_SchoolsWorkforceSummaryPercentPupil
AS
SELECT n.RunType,
       n.RunId,
       n.URN,
       n.TotalPupils,
       IIF(n.TeachersFTE > 0.0, (n.TotalPupils / n.TeachersFTE), NULL) AS PupilTeacherRatio,
       IIF(n.TotalPupils > 0.0, (n.EHCPlan / n.TotalPupils) * 100, NULL)    AS EHCPlan,
       IIF(n.TotalPupils > 0.0, (n.SENSupport / n.TotalPupils) * 100, NULL) AS SENSupport,
       n.FinanceType,
       n.OverallPhase,
       s.SchoolName,
       s.LACode,
       s.TrustCompanyNumber,
       s.NurseryProvision,
       s.SpecialClassProvision,
       s.SixthFormProvision
FROM NonFinancial n
         LEFT JOIN School s ON n.URN = s.URN
WHERE s.FederationLeadURN = s.URN
   OR s.FederationLeadURN IS NULL
GO

DROP VIEW IF EXISTS VW_SchoolsWorkforceSummaryDefaultActual
GO

CREATE VIEW VW_SchoolsWorkforceSummaryDefaultActual AS
SELECT n.RunId,
       n.URN,
       n.TotalPupils,
       IIF(n.TeachersFTE > 0.0, (n.TotalPupils / n.TeachersFTE), NULL) AS PupilTeacherRatio,
       n.EHCPlan,
       n.SENSupport,
       n.FinanceType,
       n.OverallPhase,
       s.SchoolName,
       s.LACode,
       s.TrustCompanyNumber,
       s.NurseryProvision,
       s.SpecialClassProvision,
       s.SixthFormProvision
FROM NonFinancial n
         LEFT JOIN School s ON n.URN = s.URN
WHERE n.RunType = 'default'
  AND (s.FederationLeadURN = s.URN OR s.FederationLeadURN IS NULL)
GO

DROP VIEW IF EXISTS VW_SchoolsWorkforceSummaryDefaultPercentPupil
GO

CREATE VIEW VW_SchoolsWorkforceSummaryDefaultPercentPupil AS
SELECT n.RunId,
       n.URN,
       n.TotalPupils,
       IIF(n.TeachersFTE > 0.0, (n.TotalPupils / n.TeachersFTE), NULL) AS PupilTeacherRatio,
       IIF(n.TotalPupils > 0.0, (n.EHCPlan / n.TotalPupils) * 100, NULL)    AS EHCPlan,
       IIF(n.TotalPupils > 0.0, (n.SENSupport / n.TotalPupils) * 100, NULL) AS SENSupport,
       n.FinanceType,
       n.OverallPhase,
       s.SchoolName,
       s.LACode,
       s.TrustCompanyNumber,
       s.NurseryProvision,
       s.SpecialClassProvision,
       s.SixthFormProvision
FROM NonFinancial n
         LEFT JOIN School s ON n.URN = s.URN
WHERE n.RunType = 'default'
  AND (s.FederationLeadURN = s.URN OR s.FederationLeadURN IS NULL)
GO

DROP VIEW IF EXISTS VW_SchoolsWorkforceSummaryDefaultCurrentActual
GO

CREATE VIEW VW_SchoolsWorkforceSummaryDefaultCurrentActual AS
SELECT n.URN,
       n.TotalPupils,
       IIF(n.TeachersFTE > 0.0, (n.TotalPupils / n.TeachersFTE), NULL) AS PupilTeacherRatio,
       n.EHCPlan,
       n.SENSupport,
       n.FinanceType,
       n.OverallPhase,
       s.SchoolName,
       s.LACode,
       s.TrustCompanyNumber,
       s.NurseryProvision,
       s.SpecialClassProvision,
       s.SixthFormProvision
FROM NonFinancial n
         LEFT JOIN School s ON n.URN = s.URN
WHERE n.RunType = 'default'
  AND n.RunId = (SELECT Value FROM Parameters WHERE Name = 'CurrentYear')
  AND (s.FederationLeadURN = s.URN OR s.FederationLeadURN IS NULL)
GO

DROP VIEW IF EXISTS VW_SchoolsWorkforceSummaryDefaultCurrentPercentPupil
GO

CREATE VIEW VW_SchoolsWorkforceSummaryDefaultCurrentPercentPupil AS
SELECT n.URN,
       n.TotalPupils,
       IIF(n.TeachersFTE > 0.0, (n.TotalPupils / n.TeachersFTE), NULL) AS PupilTeacherRatio,
       IIF(n.TotalPupils > 0.0, (n.EHCPlan / n.TotalPupils) * 100, NULL)    AS EHCPlan,
       IIF(n.TotalPupils > 0.0, (n.SENSupport / n.TotalPupils) * 100, NULL) AS SENSupport,
       n.FinanceType,
       n.OverallPhase,
       s.SchoolName,
       s.LACode,
       s.TrustCompanyNumber,
       s.NurseryProvision,
       s.SpecialClassProvision,
       s.SixthFormProvision
FROM NonFinancial n
         LEFT JOIN School s ON n.URN = s.URN
WHERE n.RunType = 'default'
  AND n.RunId = (SELECT Value FROM Parameters WHERE Name = 'CurrentYear')
  AND (s.FederationLeadURN = s.URN OR s.FederationLeadURN IS NULL)
GO
