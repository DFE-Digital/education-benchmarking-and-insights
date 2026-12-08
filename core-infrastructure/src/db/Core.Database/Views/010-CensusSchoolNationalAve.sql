DROP VIEW IF EXISTS VW_CensusSchoolDefaultNationalAveTotal
GO

CREATE VIEW VW_CensusSchoolDefaultNationalAveTotal AS
SELECT RunId, OverallPhase, FinanceType, TotalPupils, Workforce, WorkforceHeadcount, Teachers, SeniorLeadership, TeachingAssistant, NonClassroomSupportStaff, AuxiliaryStaff, PercentTeacherWithQualifiedStatus
FROM dbo.SchoolCensusNationalAve
WHERE Dimension = N'Total'
GO

DROP VIEW IF EXISTS VW_CensusSchoolDefaultNationalAveHeadcountPerFte
GO

CREATE VIEW VW_CensusSchoolDefaultNationalAveHeadcountPerFte AS
SELECT RunId, OverallPhase, FinanceType, TotalPupils, Workforce, WorkforceHeadcount, Teachers, SeniorLeadership, TeachingAssistant, NonClassroomSupportStaff, AuxiliaryStaff, PercentTeacherWithQualifiedStatus
FROM dbo.SchoolCensusNationalAve
WHERE Dimension = N'HeadcountPerFte'
GO

DROP VIEW IF EXISTS VW_CensusSchoolDefaultNationalAvePercentWorkforce
GO

CREATE VIEW VW_CensusSchoolDefaultNationalAvePercentWorkforce AS
SELECT RunId, OverallPhase, FinanceType, TotalPupils, Workforce, WorkforceHeadcount, Teachers, SeniorLeadership, TeachingAssistant, NonClassroomSupportStaff, AuxiliaryStaff, PercentTeacherWithQualifiedStatus
FROM dbo.SchoolCensusNationalAve
WHERE Dimension = N'PercentWorkforce'
GO

DROP VIEW IF EXISTS VW_CensusSchoolDefaultNationalAvePupilsPerStaffRole
GO

CREATE VIEW VW_CensusSchoolDefaultNationalAvePupilsPerStaffRole AS
SELECT RunId, OverallPhase, FinanceType, TotalPupils, Workforce, WorkforceHeadcount, Teachers, SeniorLeadership, TeachingAssistant, NonClassroomSupportStaff, AuxiliaryStaff, PercentTeacherWithQualifiedStatus
FROM dbo.SchoolCensusNationalAve
WHERE Dimension = N'PupilsPerStaffRole'
GO
