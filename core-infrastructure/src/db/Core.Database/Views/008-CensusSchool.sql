DROP VIEW IF EXISTS VW_CensusSchoolTotal
GO

CREATE VIEW VW_CensusSchoolTotal AS
SELECT RunId,
       RunType,
       URN,
       OverallPhase,
       FinanceType,
       TotalPupils,
       WorkforceFTE AS 'Workforce',
       WorkforceHeadcount,
       TeachersFTE AS 'Teachers',
       SeniorLeadershipFTE AS 'SeniorLeadership',
       TeachingAssistantFTE AS 'TeachingAssistant',
       NonClassroomSupportStaffFTE AS 'NonClassroomSupportStaff',
       AuxiliaryStaffFTE AS 'AuxiliaryStaff',
       PercentTeacherWithQualifiedStatus
FROM NonFinancial
GO

DROP VIEW IF EXISTS VW_CensusSchoolHeadcountPerFte
GO

CREATE VIEW VW_CensusSchoolHeadcountPerFte AS
SELECT RunId,
       RunType,
       URN,
       OverallPhase,
       FinanceType,
       TotalPupils,
       IIF(WorkforceFTE > 0.0, WorkforceHeadcount / WorkforceFTE, NULL) AS 'Workforce',
       IIF(WorkforceHeadcount > 0.0, WorkforceHeadcount / WorkforceHeadcount, NULL) AS 'WorkforceHeadcount',
       IIF(TeachersFTE > 0.0, TeachersHeadcount / TeachersFTE, NULL) AS 'Teachers',
       IIF(SeniorLeadershipFTE > 0.0, SeniorLeadershipHeadcount / SeniorLeadershipFTE, NULL) AS 'SeniorLeadership',
       IIF(TeachingAssistantFTE > 0.0, TeachingAssistantHeadcount / TeachingAssistantFTE, NULL) AS 'TeachingAssistant',
       IIF(NonClassroomSupportStaffFTE > 0.0, NonClassroomSupportStaffHeadcount / NonClassroomSupportStaffFTE, NULL) AS 'NonClassroomSupportStaff',
       IIF(AuxiliaryStaffFTE > 0.0, AuxiliaryStaffHeadcount / AuxiliaryStaffFTE, NULL) AS 'AuxiliaryStaff',
       PercentTeacherWithQualifiedStatus
FROM NonFinancial
GO

DROP VIEW IF EXISTS VW_CensusSchoolPercentWorkforce
GO

CREATE VIEW VW_CensusSchoolPercentWorkforce AS
SELECT RunId,
       RunType,
       URN,
       OverallPhase,
       FinanceType,
       TotalPupils,
       IIF(WorkforceFTE > 0.0, (WorkforceFTE / WorkforceFTE) * 100, NULL) AS 'Workforce',
       IIF(WorkforceHeadcount > 0.0, (WorkforceHeadcount / WorkforceHeadcount) * 100, NULL) AS 'WorkforceHeadcount',
       IIF(WorkforceFTE > 0.0, (TeachersFTE / WorkforceFTE) * 100, NULL) AS 'Teachers',
       IIF(WorkforceFTE > 0.0, (SeniorLeadershipFTE / WorkforceFTE) * 100, NULL) AS 'SeniorLeadership',
       IIF(WorkforceFTE > 0.0, (TeachingAssistantFTE / WorkforceFTE) * 100, NULL) AS 'TeachingAssistant',
       IIF(WorkforceFTE > 0.0, (NonClassroomSupportStaffFTE / WorkforceFTE) * 100, NULL) AS 'NonClassroomSupportStaff',
       IIF(WorkforceFTE > 0.0, (AuxiliaryStaffFTE / WorkforceFTE) * 100, NULL) AS 'AuxiliaryStaff',
       PercentTeacherWithQualifiedStatus
FROM NonFinancial
GO

DROP VIEW IF EXISTS VW_CensusSchoolPupilsPerStaffRole
GO

CREATE VIEW VW_CensusSchoolPupilsPerStaffRole AS
SELECT RunId,
       RunType,
       URN,
       OverallPhase,
       FinanceType,
       TotalPupils,
       IIF(WorkforceFTE > 0.0, TotalPupils / WorkforceFTE, NULL) AS 'Workforce',
       IIF(WorkforceHeadcount > 0.0, TotalPupils / WorkforceHeadcount, NULL) AS 'WorkforceHeadcount',
       IIF(TeachersFTE > 0.0, TotalPupils / TeachersFTE, NULL) AS 'Teachers',
       IIF(SeniorLeadershipFTE > 0.0, TotalPupils / SeniorLeadershipFTE, NULL) AS 'SeniorLeadership',
       IIF(TeachingAssistantFTE > 0.0, TotalPupils / TeachingAssistantFTE, NULL) AS 'TeachingAssistant',
       IIF(NonClassroomSupportStaffFTE > 0.0, TotalPupils / NonClassroomSupportStaffFTE, NULL) AS 'NonClassroomSupportStaff',
       IIF(AuxiliaryStaffFTE > 0.0, TotalPupils / AuxiliaryStaffFTE, NULL) AS 'AuxiliaryStaff',
       PercentTeacherWithQualifiedStatus
FROM NonFinancial
GO

DROP VIEW IF EXISTS VW_CensusSchoolDefaultNormalisedTotal
GO

CREATE VIEW VW_CensusSchoolDefaultNormalisedTotal AS
SELECT RunId,
       RunType,
       URN,
       OverallPhase,
       FinanceType,
       TotalPupils,
       NULLIF(WorkforceFTE, 0) AS 'Workforce',
       NULLIF(WorkforceHeadcount, 0) AS 'WorkforceHeadcount',
       NULLIF(TeachersFTE, 0) AS 'Teachers',
       NULLIF(SeniorLeadershipFTE, 0) AS 'SeniorLeadership',
       NULLIF(TeachingAssistantFTE, 0) AS 'TeachingAssistant',
       NULLIF(NonClassroomSupportStaffFTE, 0) AS 'NonClassroomSupportStaff',
       NULLIF(AuxiliaryStaffFTE, 0) AS 'AuxiliaryStaff',
       NULLIF(PercentTeacherWithQualifiedStatus, 0) AS 'PercentTeacherWithQualifiedStatus'
FROM NonFinancial
WHERE RunType = 'default'
GO

DROP VIEW IF EXISTS VW_CensusSchoolDefaultNormalisedHeadcountPerFte
GO

CREATE VIEW VW_CensusSchoolDefaultNormalisedHeadcountPerFte AS
SELECT RunId,
       RunType,
       URN,
       OverallPhase,
       FinanceType,
       TotalPupils,
       IIF(WorkforceFTE > 0.0 AND WorkforceHeadcount != 0, WorkforceHeadcount / WorkforceFTE, NULL) AS 'Workforce',
       IIF(WorkforceHeadcount > 0.0, WorkforceHeadcount / WorkforceHeadcount, NULL) AS 'WorkforceHeadcount',
       IIF(TeachersFTE > 0.0 AND TeachersHeadcount != 0, TeachersHeadcount / TeachersFTE, NULL) AS 'Teachers',
       IIF(SeniorLeadershipFTE > 0.0 AND SeniorLeadershipHeadcount != 0, SeniorLeadershipHeadcount / SeniorLeadershipFTE, NULL) AS 'SeniorLeadership',
       IIF(TeachingAssistantFTE > 0.0 AND TeachingAssistantHeadcount != 0, TeachingAssistantHeadcount / TeachingAssistantFTE, NULL) AS 'TeachingAssistant',
       IIF(NonClassroomSupportStaffFTE > 0.0 AND NonClassroomSupportStaffHeadcount != 0, NonClassroomSupportStaffHeadcount / NonClassroomSupportStaffFTE, NULL) AS 'NonClassroomSupportStaff',
       IIF(AuxiliaryStaffFTE > 0.0 AND AuxiliaryStaffHeadcount != 0, AuxiliaryStaffHeadcount / AuxiliaryStaffFTE, NULL) AS 'AuxiliaryStaff',
       NULLIF(PercentTeacherWithQualifiedStatus, 0) AS 'PercentTeacherWithQualifiedStatus'
FROM NonFinancial
WHERE RunType = 'default'
GO

DROP VIEW IF EXISTS VW_CensusSchoolDefaultNormalisedPercentWorkforce
GO

CREATE VIEW VW_CensusSchoolDefaultNormalisedPercentWorkforce AS
SELECT RunId,
       RunType,
       URN,
       OverallPhase,
       FinanceType,
       TotalPupils,
       IIF(WorkforceFTE > 0.0, (WorkforceFTE / WorkforceFTE) * 100, NULL) AS 'Workforce',
       IIF(WorkforceHeadcount > 0.0, (WorkforceHeadcount / WorkforceHeadcount) * 100, NULL) AS 'WorkforceHeadcount',
       IIF(WorkforceFTE > 0.0 AND TeachersFTE != 0, (TeachersFTE / WorkforceFTE) * 100, NULL) AS 'Teachers',
       IIF(WorkforceFTE > 0.0 AND SeniorLeadershipFTE != 0, (SeniorLeadershipFTE / WorkforceFTE) * 100, NULL) AS 'SeniorLeadership',
       IIF(WorkforceFTE > 0.0 AND TeachingAssistantFTE != 0, (TeachingAssistantFTE / WorkforceFTE) * 100, NULL) AS 'TeachingAssistant',
       IIF(WorkforceFTE > 0.0 AND NonClassroomSupportStaffFTE != 0, (NonClassroomSupportStaffFTE / WorkforceFTE) * 100, NULL) AS 'NonClassroomSupportStaff',
       IIF(WorkforceFTE > 0.0 AND AuxiliaryStaffFTE != 0, (AuxiliaryStaffFTE / WorkforceFTE) * 100, NULL) AS 'AuxiliaryStaff',
       NULLIF(PercentTeacherWithQualifiedStatus, 0) AS 'PercentTeacherWithQualifiedStatus'
FROM NonFinancial
WHERE RunType = 'default'
GO

DROP VIEW IF EXISTS VW_CensusSchoolDefaultNormalisedPupilsPerStaffRole
GO

CREATE VIEW VW_CensusSchoolDefaultNormalisedPupilsPerStaffRole AS
SELECT RunId,
       RunType,
       URN,
       OverallPhase,
       FinanceType,
       TotalPupils,
       IIF(WorkforceFTE > 0.0 AND TotalPupils != 0, TotalPupils / WorkforceFTE, NULL) AS 'Workforce',
       IIF(WorkforceHeadcount > 0.0 AND TotalPupils != 0, TotalPupils / WorkforceHeadcount, NULL) AS 'WorkforceHeadcount',
       IIF(TeachersFTE > 0.0 AND TotalPupils != 0, TotalPupils / TeachersFTE, NULL) AS 'Teachers',
       IIF(SeniorLeadershipFTE > 0.0 AND TotalPupils != 0, TotalPupils / SeniorLeadershipFTE, NULL) AS 'SeniorLeadership',
       IIF(TeachingAssistantFTE > 0.0 AND TotalPupils != 0, TotalPupils / TeachingAssistantFTE, NULL) AS 'TeachingAssistant',
       IIF(NonClassroomSupportStaffFTE > 0.0 AND TotalPupils != 0, TotalPupils / NonClassroomSupportStaffFTE, NULL) AS 'NonClassroomSupportStaff',
       IIF(AuxiliaryStaffFTE > 0.0 AND TotalPupils != 0, TotalPupils / AuxiliaryStaffFTE, NULL) AS 'AuxiliaryStaff',
       NULLIF(PercentTeacherWithQualifiedStatus, 0) AS 'PercentTeacherWithQualifiedStatus'
FROM NonFinancial
WHERE RunType = 'default'
GO

DROP VIEW IF EXISTS VW_CensusSchoolDefaultTotal
GO

CREATE VIEW VW_CensusSchoolDefaultTotal AS
SELECT RunId,
       RunType,
       URN,
       OverallPhase,
       FinanceType,
       TotalPupils,
       WorkforceFTE AS 'Workforce',
       WorkforceHeadcount,
       TeachersFTE AS 'Teachers',
       SeniorLeadershipFTE AS 'SeniorLeadership',
       TeachingAssistantFTE AS 'TeachingAssistant',
       NonClassroomSupportStaffFTE AS 'NonClassroomSupportStaff',
       AuxiliaryStaffFTE AS 'AuxiliaryStaff',
       PercentTeacherWithQualifiedStatus
FROM NonFinancial
WHERE RunType = 'default'
GO

DROP VIEW IF EXISTS VW_CensusSchoolDefaultHeadcountPerFte
GO

CREATE VIEW VW_CensusSchoolDefaultHeadcountPerFte AS
SELECT RunId,
       RunType,
       URN,
       OverallPhase,
       FinanceType,
       TotalPupils,
       IIF(WorkforceFTE > 0.0, WorkforceHeadcount / WorkforceFTE, NULL) AS 'Workforce',
       IIF(WorkforceHeadcount > 0.0, WorkforceHeadcount / WorkforceHeadcount, NULL) AS 'WorkforceHeadcount',
       IIF(TeachersFTE > 0.0, TeachersHeadcount / TeachersFTE, NULL) AS 'Teachers',
       IIF(SeniorLeadershipFTE > 0.0, SeniorLeadershipHeadcount / SeniorLeadershipFTE, NULL) AS 'SeniorLeadership',
       IIF(TeachingAssistantFTE > 0.0, TeachingAssistantHeadcount / TeachingAssistantFTE, NULL) AS 'TeachingAssistant',
       IIF(NonClassroomSupportStaffFTE > 0.0, NonClassroomSupportStaffHeadcount / NonClassroomSupportStaffFTE, NULL) AS 'NonClassroomSupportStaff',
       IIF(AuxiliaryStaffFTE > 0.0, AuxiliaryStaffHeadcount / AuxiliaryStaffFTE, NULL) AS 'AuxiliaryStaff',
       PercentTeacherWithQualifiedStatus
FROM NonFinancial
WHERE RunType = 'default'
GO

DROP VIEW IF EXISTS VW_CensusSchoolDefaultPercentWorkforce
GO

CREATE VIEW VW_CensusSchoolDefaultPercentWorkforce AS
SELECT RunId,
       RunType,
       URN,
       OverallPhase,
       FinanceType,
       TotalPupils,
       IIF(WorkforceFTE > 0.0, (WorkforceFTE / WorkforceFTE) * 100, NULL) AS 'Workforce',
       IIF(WorkforceHeadcount > 0.0, (WorkforceHeadcount / WorkforceHeadcount) * 100, NULL) AS 'WorkforceHeadcount',
       IIF(WorkforceFTE > 0.0, (TeachersFTE / WorkforceFTE) * 100, NULL) AS 'Teachers',
       IIF(WorkforceFTE > 0.0, (SeniorLeadershipFTE / WorkforceFTE) * 100, NULL) AS 'SeniorLeadership',
       IIF(WorkforceFTE > 0.0, (TeachingAssistantFTE / WorkforceFTE) * 100, NULL) AS 'TeachingAssistant',
       IIF(WorkforceFTE > 0.0, (NonClassroomSupportStaffFTE / WorkforceFTE) * 100, NULL) AS 'NonClassroomSupportStaff',
       IIF(WorkforceFTE > 0.0, (AuxiliaryStaffFTE / WorkforceFTE) * 100, NULL) AS 'AuxiliaryStaff',
       PercentTeacherWithQualifiedStatus
FROM NonFinancial
WHERE RunType = 'default'
GO

DROP VIEW IF EXISTS VW_CensusSchoolDefaultPupilsPerStaffRole
GO

CREATE VIEW VW_CensusSchoolDefaultPupilsPerStaffRole AS
SELECT RunId,
       RunType,
       URN,
       OverallPhase,
       FinanceType,
       TotalPupils,
       IIF(WorkforceFTE > 0.0, TotalPupils / WorkforceFTE, NULL) AS 'Workforce',
       IIF(WorkforceHeadcount > 0.0, TotalPupils / WorkforceHeadcount, NULL) AS 'WorkforceHeadcount',
       IIF(TeachersFTE > 0.0, TotalPupils / TeachersFTE, NULL) AS 'Teachers',
       IIF(SeniorLeadershipFTE > 0.0, TotalPupils / SeniorLeadershipFTE, NULL) AS 'SeniorLeadership',
       IIF(TeachingAssistantFTE > 0.0, TotalPupils / TeachingAssistantFTE, NULL) AS 'TeachingAssistant',
       IIF(NonClassroomSupportStaffFTE > 0.0, TotalPupils / NonClassroomSupportStaffFTE, NULL) AS 'NonClassroomSupportStaff',
       IIF(AuxiliaryStaffFTE > 0.0, TotalPupils / AuxiliaryStaffFTE, NULL) AS 'AuxiliaryStaff',
       PercentTeacherWithQualifiedStatus
FROM NonFinancial
WHERE RunType = 'default'
GO

DROP VIEW IF EXISTS VW_CensusSchoolDefaultCurrentTotal
GO

CREATE VIEW VW_CensusSchoolDefaultCurrentTotal AS
SELECT c.RunId,
       c.RunType,
       c.URN,
       c.OverallPhase,
       c.FinanceType,
       c.TotalPupils,
       c.WorkforceFTE AS 'Workforce',
       c.WorkforceHeadcount,
       c.TeachersFTE AS 'Teachers',
       c.SeniorLeadershipFTE AS 'SeniorLeadership',
       c.TeachingAssistantFTE AS 'TeachingAssistant',
       c.NonClassroomSupportStaffFTE AS 'NonClassroomSupportStaff',
       c.AuxiliaryStaffFTE AS 'AuxiliaryStaff',
       c.PercentTeacherWithQualifiedStatus,
       s.SchoolName,
       s.SchoolType,
       s.LAName,
       s.TrustCompanyNumber,
       s.LaCode
FROM School s
         INNER JOIN NonFinancial c ON c.URN = s.URN
WHERE c.RunType = 'default'
  AND c.RunId = (SELECT Value FROM Parameters WHERE Name = 'CurrentYear')
GO

DROP VIEW IF EXISTS VW_CensusSchoolDefaultCurrentHeadcountPerFte
GO

CREATE VIEW VW_CensusSchoolDefaultCurrentHeadcountPerFte AS
SELECT c.RunId,
       c.RunType,
       c.URN,
       c.OverallPhase,
       c.FinanceType,
       c.TotalPupils,
       IIF(c.WorkforceFTE > 0.0, c.WorkforceHeadcount / c.WorkforceFTE, NULL) AS 'Workforce',
       IIF(c.WorkforceHeadcount > 0.0, c.WorkforceHeadcount / c.WorkforceHeadcount, NULL) AS 'WorkforceHeadcount',
       IIF(c.TeachersFTE > 0.0, c.TeachersHeadcount / c.TeachersFTE, NULL) AS 'Teachers',
       IIF(c.SeniorLeadershipFTE > 0.0, c.SeniorLeadershipHeadcount / c.SeniorLeadershipFTE, NULL) AS 'SeniorLeadership',
       IIF(c.TeachingAssistantFTE > 0.0, c.TeachingAssistantHeadcount / c.TeachingAssistantFTE, NULL) AS 'TeachingAssistant',
       IIF(c.NonClassroomSupportStaffFTE > 0.0, c.NonClassroomSupportStaffHeadcount / c.NonClassroomSupportStaffFTE, NULL) AS 'NonClassroomSupportStaff',
       IIF(c.AuxiliaryStaffFTE > 0.0, c.AuxiliaryStaffHeadcount / c.AuxiliaryStaffFTE, NULL) AS 'AuxiliaryStaff',
       c.PercentTeacherWithQualifiedStatus,
       s.SchoolName,
       s.SchoolType,
       s.LAName,
       s.TrustCompanyNumber,
       s.LaCode
FROM School s
         INNER JOIN NonFinancial c ON c.URN = s.URN
WHERE c.RunType = 'default'
  AND c.RunId = (SELECT Value FROM Parameters WHERE Name = 'CurrentYear')
GO

DROP VIEW IF EXISTS VW_CensusSchoolDefaultCurrentPercentWorkforce
GO

CREATE VIEW VW_CensusSchoolDefaultCurrentPercentWorkforce AS
SELECT c.RunId,
       c.RunType,
       c.URN,
       c.OverallPhase,
       c.FinanceType,
       c.TotalPupils,
       IIF(c.WorkforceFTE > 0.0, (c.WorkforceFTE / c.WorkforceFTE) * 100, NULL) AS 'Workforce',
       IIF(c.WorkforceHeadcount > 0.0, (c.WorkforceHeadcount / c.WorkforceHeadcount) * 100, NULL) AS 'WorkforceHeadcount',
       IIF(c.WorkforceFTE > 0.0, (c.TeachersFTE / c.WorkforceFTE) * 100, NULL) AS 'Teachers',
       IIF(c.WorkforceFTE > 0.0, (c.SeniorLeadershipFTE / c.WorkforceFTE) * 100, NULL) AS 'SeniorLeadership',
       IIF(c.WorkforceFTE > 0.0, (c.TeachingAssistantFTE / c.WorkforceFTE) * 100, NULL) AS 'TeachingAssistant',
       IIF(c.WorkforceFTE > 0.0, (c.NonClassroomSupportStaffFTE / c.WorkforceFTE) * 100, NULL) AS 'NonClassroomSupportStaff',
       IIF(c.WorkforceFTE > 0.0, (c.AuxiliaryStaffFTE / c.WorkforceFTE) * 100, NULL) AS 'AuxiliaryStaff',
       c.PercentTeacherWithQualifiedStatus,
       s.SchoolName,
       s.SchoolType,
       s.LAName,
       s.TrustCompanyNumber,
       s.LaCode
FROM School s
         INNER JOIN NonFinancial c ON c.URN = s.URN
WHERE c.RunType = 'default'
  AND c.RunId = (SELECT Value FROM Parameters WHERE Name = 'CurrentYear')
GO

DROP VIEW IF EXISTS VW_CensusSchoolDefaultCurrentPupilsPerStaffRole
GO

CREATE VIEW VW_CensusSchoolDefaultCurrentPupilsPerStaffRole AS
SELECT c.RunId,
       c.RunType,
       c.URN,
       c.OverallPhase,
       c.FinanceType,
       c.TotalPupils,
       IIF(c.WorkforceFTE > 0.0, c.TotalPupils / c.WorkforceFTE, NULL) AS 'Workforce',
       IIF(c.WorkforceHeadcount > 0.0, c.TotalPupils / c.WorkforceHeadcount, NULL) AS 'WorkforceHeadcount',
       IIF(c.TeachersFTE > 0.0, c.TotalPupils / c.TeachersFTE, NULL) AS 'Teachers',
       IIF(c.SeniorLeadershipFTE > 0.0, c.TotalPupils / c.SeniorLeadershipFTE, NULL) AS 'SeniorLeadership',
       IIF(c.TeachingAssistantFTE > 0.0, c.TotalPupils / c.TeachingAssistantFTE, NULL) AS 'TeachingAssistant',
       IIF(c.NonClassroomSupportStaffFTE > 0.0, c.TotalPupils / c.NonClassroomSupportStaffFTE, NULL) AS 'NonClassroomSupportStaff',
       IIF(c.AuxiliaryStaffFTE > 0.0, c.TotalPupils / c.AuxiliaryStaffFTE, NULL) AS 'AuxiliaryStaff',
       c.PercentTeacherWithQualifiedStatus,
       s.SchoolName,
       s.SchoolType,
       s.LAName,
       s.TrustCompanyNumber,
       s.LaCode
FROM School s
         INNER JOIN NonFinancial c ON c.URN = s.URN
WHERE c.RunType = 'default'
  AND c.RunId = (SELECT Value FROM Parameters WHERE Name = 'CurrentYear')
GO

DROP VIEW IF EXISTS VW_CensusSchoolCustomTotal
GO

CREATE VIEW VW_CensusSchoolCustomTotal AS
SELECT c.RunId,
       c.RunType,
       c.URN,
       c.OverallPhase,
       c.FinanceType,
       c.TotalPupils,
       c.WorkforceFTE AS 'Workforce',
       c.WorkforceHeadcount,
       c.TeachersFTE AS 'Teachers',
       c.SeniorLeadershipFTE AS 'SeniorLeadership',
       c.TeachingAssistantFTE AS 'TeachingAssistant',
       c.NonClassroomSupportStaffFTE AS 'NonClassroomSupportStaff',
       c.AuxiliaryStaffFTE AS 'AuxiliaryStaff',
       c.PercentTeacherWithQualifiedStatus,
       s.SchoolName,
       s.SchoolType,
       s.LAName
FROM School s
         INNER JOIN NonFinancial c ON c.URN = s.URN
WHERE c.RunType = 'custom'
GO

DROP VIEW IF EXISTS VW_CensusSchoolCustomHeadcountPerFte
GO

CREATE VIEW VW_CensusSchoolCustomHeadcountPerFte AS
SELECT c.RunId,
       c.RunType,
       c.URN,
       c.OverallPhase,
       c.FinanceType,
       c.TotalPupils,
       IIF(c.WorkforceFTE > 0.0, c.WorkforceHeadcount / c.WorkforceFTE, NULL) AS 'Workforce',
       IIF(c.WorkforceHeadcount > 0.0, c.WorkforceHeadcount / c.WorkforceHeadcount, NULL) AS 'WorkforceHeadcount',
       IIF(c.TeachersFTE > 0.0, c.TeachersHeadcount / c.TeachersFTE, NULL) AS 'Teachers',
       IIF(c.SeniorLeadershipFTE > 0.0, c.SeniorLeadershipHeadcount / c.SeniorLeadershipFTE, NULL) AS 'SeniorLeadership',
       IIF(c.TeachingAssistantFTE > 0.0, c.TeachingAssistantHeadcount / c.TeachingAssistantFTE, NULL) AS 'TeachingAssistant',
       IIF(c.NonClassroomSupportStaffFTE > 0.0, c.NonClassroomSupportStaffHeadcount / c.NonClassroomSupportStaffFTE, NULL) AS 'NonClassroomSupportStaff',
       IIF(c.AuxiliaryStaffFTE > 0.0, c.AuxiliaryStaffHeadcount / c.AuxiliaryStaffFTE, NULL) AS 'AuxiliaryStaff',
       c.PercentTeacherWithQualifiedStatus,
       s.SchoolName,
       s.SchoolType,
       s.LAName
FROM School s
         INNER JOIN NonFinancial c ON c.URN = s.URN
WHERE c.RunType = 'custom'
GO

DROP VIEW IF EXISTS VW_CensusSchoolCustomPercentWorkforce
GO

CREATE VIEW VW_CensusSchoolCustomPercentWorkforce AS
SELECT c.RunId,
       c.RunType,
       c.URN,
       c.OverallPhase,
       c.FinanceType,
       c.TotalPupils,
       IIF(c.WorkforceFTE > 0.0, (c.WorkforceFTE / c.WorkforceFTE) * 100, NULL) AS 'Workforce',
       IIF(c.WorkforceHeadcount > 0.0, (c.WorkforceHeadcount / c.WorkforceHeadcount) * 100, NULL) AS 'WorkforceHeadcount',
       IIF(c.WorkforceFTE > 0.0, (c.TeachersFTE / c.WorkforceFTE) * 100, NULL) AS 'Teachers',
       IIF(c.WorkforceFTE > 0.0, (c.SeniorLeadershipFTE / c.WorkforceFTE) * 100, NULL) AS 'SeniorLeadership',
       IIF(c.WorkforceFTE > 0.0, (c.TeachingAssistantFTE / c.WorkforceFTE) * 100, NULL) AS 'TeachingAssistant',
       IIF(c.WorkforceFTE > 0.0, (c.NonClassroomSupportStaffFTE / c.WorkforceFTE) * 100, NULL) AS 'NonClassroomSupportStaff',
       IIF(c.WorkforceFTE > 0.0, (c.AuxiliaryStaffFTE / c.WorkforceFTE) * 100, NULL) AS 'AuxiliaryStaff',
       c.PercentTeacherWithQualifiedStatus,
       s.SchoolName,
       s.SchoolType,
       s.LAName
FROM School s
         INNER JOIN NonFinancial c ON c.URN = s.URN
WHERE c.RunType = 'custom'
GO

DROP VIEW IF EXISTS VW_CensusSchoolCustomPupilsPerStaffRole
GO

CREATE VIEW VW_CensusSchoolCustomPupilsPerStaffRole AS
SELECT c.RunId,
       c.RunType,
       c.URN,
       c.OverallPhase,
       c.FinanceType,
       c.TotalPupils,
       IIF(c.WorkforceFTE > 0.0, c.TotalPupils / c.WorkforceFTE, NULL) AS 'Workforce',
       IIF(c.WorkforceHeadcount > 0.0, c.TotalPupils / c.WorkforceHeadcount, NULL) AS 'WorkforceHeadcount',
       IIF(c.TeachersFTE > 0.0, c.TotalPupils / c.TeachersFTE, NULL) AS 'Teachers',
       IIF(c.SeniorLeadershipFTE > 0.0, c.TotalPupils / c.SeniorLeadershipFTE, NULL) AS 'SeniorLeadership',
       IIF(c.TeachingAssistantFTE > 0.0, c.TotalPupils / c.TeachingAssistantFTE, NULL) AS 'TeachingAssistant',
       IIF(c.NonClassroomSupportStaffFTE > 0.0, c.TotalPupils / c.NonClassroomSupportStaffFTE, NULL) AS 'NonClassroomSupportStaff',
       IIF(c.AuxiliaryStaffFTE > 0.0, c.TotalPupils / c.AuxiliaryStaffFTE, NULL) AS 'AuxiliaryStaff',
       c.PercentTeacherWithQualifiedStatus,
       s.SchoolName,
       s.SchoolType,
       s.LAName
FROM School s
         INNER JOIN NonFinancial c ON c.URN = s.URN
WHERE c.RunType = 'custom'
GO
