DROP VIEW IF EXISTS VW_CensusSchoolDefaultNationalAveTotal
GO

CREATE VIEW VW_CensusSchoolDefaultNationalAveTotal AS
SELECT RunId
     , OverallPhase
     , FinanceType
     , Avg(TotalPupils) AS TotalPupils
     , Avg(NULLIF(WorkforceFTE, 0)) AS Workforce
     , Avg(NULLIF(WorkforceHeadcount, 0)) AS WorkforceHeadcount
     , Avg(NULLIF(TeachersFTE, 0)) AS Teachers
     , Avg(NULLIF(SeniorLeadershipFTE, 0)) AS SeniorLeadership
     , Avg(NULLIF(TeachingAssistantFTE, 0)) AS TeachingAssistant
     , Avg(NULLIF(NonClassroomSupportStaffFTE, 0)) AS NonClassroomSupportStaff
     , Avg(NULLIF(AuxiliaryStaffFTE, 0)) AS AuxiliaryStaff
     , Avg(NULLIF(PercentTeacherWithQualifiedStatus, 0)) AS PercentTeacherWithQualifiedStatus
FROM NonFinancial
WHERE RunType = 'default'
GROUP BY RunId
       , FinanceType
       , OverallPhase
GO

DROP VIEW IF EXISTS VW_CensusSchoolDefaultNationalAveHeadcountPerFte
GO

CREATE VIEW VW_CensusSchoolDefaultNationalAveHeadcountPerFte AS
SELECT RunId
     , OverallPhase
     , FinanceType
     , Avg(TotalPupils) AS TotalPupils
     , Avg(IIF(WorkforceFTE > 0.0 AND WorkforceHeadcount != 0, WorkforceHeadcount / WorkforceFTE, NULL)) AS Workforce
     , Avg(IIF(WorkforceHeadcount > 0.0, WorkforceHeadcount / WorkforceHeadcount, NULL)) AS WorkforceHeadcount
     , Avg(IIF(TeachersFTE > 0.0 AND TeachersHeadcount != 0, TeachersHeadcount / TeachersFTE, NULL)) AS Teachers
     , Avg(IIF(SeniorLeadershipFTE > 0.0 AND SeniorLeadershipHeadcount != 0, SeniorLeadershipHeadcount / SeniorLeadershipFTE, NULL)) AS SeniorLeadership
     , Avg(IIF(TeachingAssistantFTE > 0.0 AND TeachingAssistantHeadcount != 0, TeachingAssistantHeadcount / TeachingAssistantFTE, NULL)) AS TeachingAssistant
     , Avg(IIF(NonClassroomSupportStaffFTE > 0.0 AND NonClassroomSupportStaffHeadcount != 0, NonClassroomSupportStaffHeadcount / NonClassroomSupportStaffFTE, NULL)) AS NonClassroomSupportStaff
     , Avg(IIF(AuxiliaryStaffFTE > 0.0 AND AuxiliaryStaffHeadcount != 0, AuxiliaryStaffHeadcount / AuxiliaryStaffFTE, NULL)) AS AuxiliaryStaff
     , Avg(NULLIF(PercentTeacherWithQualifiedStatus, 0)) AS PercentTeacherWithQualifiedStatus
FROM NonFinancial
WHERE RunType = 'default'
GROUP BY RunId
       , FinanceType
       , OverallPhase
GO

DROP VIEW IF EXISTS VW_CensusSchoolDefaultNationalAvePercentWorkforce
GO

CREATE VIEW VW_CensusSchoolDefaultNationalAvePercentWorkforce AS
SELECT RunId
     , OverallPhase
     , FinanceType
     , Avg(TotalPupils) AS TotalPupils
     , Avg(IIF(WorkforceFTE > 0.0, (WorkforceFTE / WorkforceFTE) * 100, NULL)) AS Workforce
     , Avg(IIF(WorkforceHeadcount > 0.0, (WorkforceHeadcount / WorkforceHeadcount) * 100, NULL)) AS WorkforceHeadcount
     , Avg(IIF(WorkforceFTE > 0.0 AND TeachersFTE != 0, (TeachersFTE / WorkforceFTE) * 100, NULL)) AS Teachers
     , Avg(IIF(WorkforceFTE > 0.0 AND SeniorLeadershipFTE != 0, (SeniorLeadershipFTE / WorkforceFTE) * 100, NULL)) AS SeniorLeadership
     , Avg(IIF(WorkforceFTE > 0.0 AND TeachingAssistantFTE != 0, (TeachingAssistantFTE / WorkforceFTE) * 100, NULL)) AS TeachingAssistant
     , Avg(IIF(WorkforceFTE > 0.0 AND NonClassroomSupportStaffFTE != 0, (NonClassroomSupportStaffFTE / WorkforceFTE) * 100, NULL)) AS NonClassroomSupportStaff
     , Avg(IIF(WorkforceFTE > 0.0 AND AuxiliaryStaffFTE != 0, (AuxiliaryStaffFTE / WorkforceFTE) * 100, NULL)) AS AuxiliaryStaff
     , Avg(NULLIF(PercentTeacherWithQualifiedStatus, 0)) AS PercentTeacherWithQualifiedStatus
FROM NonFinancial
WHERE RunType = 'default'
GROUP BY RunId
       , FinanceType
       , OverallPhase
GO

DROP VIEW IF EXISTS VW_CensusSchoolDefaultNationalAvePupilsPerStaffRole
GO

CREATE VIEW VW_CensusSchoolDefaultNationalAvePupilsPerStaffRole AS
SELECT RunId
     , OverallPhase
     , FinanceType
     , Avg(TotalPupils) AS TotalPupils
     , Avg(IIF(WorkforceFTE > 0.0 AND TotalPupils != 0, TotalPupils / WorkforceFTE, NULL)) AS Workforce
     , Avg(IIF(WorkforceHeadcount > 0.0 AND TotalPupils != 0, TotalPupils / WorkforceHeadcount, NULL)) AS WorkforceHeadcount
     , Avg(IIF(TeachersFTE > 0.0 AND TotalPupils != 0, TotalPupils / TeachersFTE, NULL)) AS Teachers
     , Avg(IIF(SeniorLeadershipFTE > 0.0 AND TotalPupils != 0, TotalPupils / SeniorLeadershipFTE, NULL)) AS SeniorLeadership
     , Avg(IIF(TeachingAssistantFTE > 0.0 AND TotalPupils != 0, TotalPupils / TeachingAssistantFTE, NULL)) AS TeachingAssistant
     , Avg(IIF(NonClassroomSupportStaffFTE > 0.0 AND TotalPupils != 0, TotalPupils / NonClassroomSupportStaffFTE, NULL)) AS NonClassroomSupportStaff
     , Avg(IIF(AuxiliaryStaffFTE > 0.0 AND TotalPupils != 0, TotalPupils / AuxiliaryStaffFTE, NULL)) AS AuxiliaryStaff
     , Avg(NULLIF(PercentTeacherWithQualifiedStatus, 0)) AS PercentTeacherWithQualifiedStatus
FROM NonFinancial
WHERE RunType = 'default'
GROUP BY RunId
       , FinanceType
       , OverallPhase
GO
