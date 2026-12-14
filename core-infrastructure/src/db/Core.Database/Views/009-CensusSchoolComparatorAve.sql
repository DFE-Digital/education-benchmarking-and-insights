DROP VIEW IF EXISTS VW_CensusSchoolDefaultComparatorAveTotal
GO

CREATE VIEW VW_CensusSchoolDefaultComparatorAveTotal AS
SELECT URN, RunId, TotalPupils, Workforce, WorkforceHeadcount, Teachers, SeniorLeadership, TeachingAssistant, NonClassroomSupportStaff, AuxiliaryStaff, PercentTeacherWithQualifiedStatus
FROM dbo.SchoolCensusComparatorAve
WHERE Dimension = N'Total'
GO

DROP VIEW IF EXISTS VW_CensusSchoolDefaultComparatorAveHeadcountPerFte
GO

CREATE VIEW VW_CensusSchoolDefaultComparatorAveHeadcountPerFte AS
SELECT URN, RunId, TotalPupils, Workforce, WorkforceHeadcount, Teachers, SeniorLeadership, TeachingAssistant, NonClassroomSupportStaff, AuxiliaryStaff, PercentTeacherWithQualifiedStatus
FROM dbo.SchoolCensusComparatorAve
WHERE Dimension = N'HeadcountPerFte'
GO

DROP VIEW IF EXISTS VW_CensusSchoolDefaultComparatorAvePercentWorkforce
GO

CREATE VIEW VW_CensusSchoolDefaultComparatorAvePercentWorkforce AS
SELECT URN, RunId, TotalPupils, Workforce, WorkforceHeadcount, Teachers, SeniorLeadership, TeachingAssistant, NonClassroomSupportStaff, AuxiliaryStaff, PercentTeacherWithQualifiedStatus
FROM dbo.SchoolCensusComparatorAve
WHERE Dimension = N'PercentWorkforce'
GO

DROP VIEW IF EXISTS VW_CensusSchoolDefaultComparatorAvePupilsPerStaffRole
GO

CREATE VIEW VW_CensusSchoolDefaultComparatorAvePupilsPerStaffRole AS
SELECT URN, RunId, TotalPupils, Workforce, WorkforceHeadcount, Teachers, SeniorLeadership, TeachingAssistant, NonClassroomSupportStaff, AuxiliaryStaff, PercentTeacherWithQualifiedStatus
FROM dbo.SchoolCensusComparatorAve
WHERE Dimension = N'PupilsPerStaffRole'
GO
