DROP VIEW IF EXISTS VW_CensusSchoolDefaultComparatorAveTotal
GO

CREATE VIEW VW_CensusSchoolDefaultComparatorAveTotal AS
SELECT cs.URN
     , cs.RunId
     , Avg(c.TotalPupils) AS TotalPupils
     , Avg(NULLIF(c.WorkforceFTE, 0)) AS Workforce
     , Avg(NULLIF(c.WorkforceHeadcount, 0)) AS WorkforceHeadcount
     , Avg(NULLIF(c.TeachersFTE, 0)) AS Teachers
     , Avg(NULLIF(c.SeniorLeadershipFTE, 0)) AS SeniorLeadership
     , Avg(NULLIF(c.TeachingAssistantFTE, 0)) AS TeachingAssistant
     , Avg(NULLIF(c.NonClassroomSupportStaffFTE, 0)) AS NonClassroomSupportStaff
     , Avg(NULLIF(c.AuxiliaryStaffFTE, 0)) AS AuxiliaryStaff
     , Avg(NULLIF(c.PercentTeacherWithQualifiedStatus, 0)) AS PercentTeacherWithQualifiedStatus
FROM ComparatorSet cs
         CROSS APPLY OPENJSON(cs.Pupil) WITH (ComparatorURN nvarchar(6) '$') j
         INNER JOIN NonFinancial c
                    ON c.RunType = 'default'
                        AND c.RunId = cs.RunId
                        AND c.URN = j.ComparatorURN
WHERE cs.RunType = 'default'
GROUP BY cs.URN
       , cs.RunId
GO

DROP VIEW IF EXISTS VW_CensusSchoolDefaultComparatorAveHeadcountPerFte
GO

CREATE VIEW VW_CensusSchoolDefaultComparatorAveHeadcountPerFte AS
SELECT cs.URN
     , cs.RunId
     , Avg(c.TotalPupils) AS TotalPupils
     , Avg(IIF(c.WorkforceFTE > 0.0 AND c.WorkforceHeadcount != 0, c.WorkforceHeadcount / c.WorkforceFTE, NULL)) AS Workforce
     , Avg(IIF(c.WorkforceHeadcount > 0.0, c.WorkforceHeadcount / c.WorkforceHeadcount, NULL)) AS WorkforceHeadcount
     , Avg(IIF(c.TeachersFTE > 0.0 AND c.TeachersHeadcount != 0, c.TeachersHeadcount / c.TeachersFTE, NULL)) AS Teachers
     , Avg(IIF(c.SeniorLeadershipFTE > 0.0 AND c.SeniorLeadershipHeadcount != 0, c.SeniorLeadershipHeadcount / c.SeniorLeadershipFTE, NULL)) AS SeniorLeadership
     , Avg(IIF(c.TeachingAssistantFTE > 0.0 AND c.TeachingAssistantHeadcount != 0, c.TeachingAssistantHeadcount / c.TeachingAssistantFTE, NULL)) AS TeachingAssistant
     , Avg(IIF(c.NonClassroomSupportStaffFTE > 0.0 AND c.NonClassroomSupportStaffHeadcount != 0, c.NonClassroomSupportStaffHeadcount / c.NonClassroomSupportStaffFTE, NULL)) AS NonClassroomSupportStaff
     , Avg(IIF(c.AuxiliaryStaffFTE > 0.0 AND c.AuxiliaryStaffHeadcount != 0, c.AuxiliaryStaffHeadcount / c.AuxiliaryStaffFTE, NULL)) AS AuxiliaryStaff
     , Avg(NULLIF(c.PercentTeacherWithQualifiedStatus, 0)) AS PercentTeacherWithQualifiedStatus
FROM ComparatorSet cs
         CROSS APPLY OPENJSON(cs.Pupil) WITH (ComparatorURN nvarchar(6) '$') j
         INNER JOIN NonFinancial c
                    ON c.RunType = 'default'
                        AND c.RunId = cs.RunId
                        AND c.URN = j.ComparatorURN
WHERE cs.RunType = 'default'
GROUP BY cs.URN
       , cs.RunId
GO

DROP VIEW IF EXISTS VW_CensusSchoolDefaultComparatorAvePercentWorkforce
GO

CREATE VIEW VW_CensusSchoolDefaultComparatorAvePercentWorkforce AS
SELECT cs.URN
     , cs.RunId
     , Avg(c.TotalPupils) AS TotalPupils
     , Avg(IIF(c.WorkforceFTE > 0.0, (c.WorkforceFTE / c.WorkforceFTE) * 100, NULL)) AS Workforce
     , Avg(IIF(c.WorkforceHeadcount > 0.0, (c.WorkforceHeadcount / c.WorkforceHeadcount) * 100, NULL)) AS WorkforceHeadcount
     , Avg(IIF(c.WorkforceFTE > 0.0 AND c.TeachersFTE != 0, (c.TeachersFTE / c.WorkforceFTE) * 100, NULL)) AS Teachers
     , Avg(IIF(c.WorkforceFTE > 0.0 AND c.SeniorLeadershipFTE != 0, (c.SeniorLeadershipFTE / c.WorkforceFTE) * 100, NULL)) AS SeniorLeadership
     , Avg(IIF(c.WorkforceFTE > 0.0 AND c.TeachingAssistantFTE != 0, (c.TeachingAssistantFTE / c.WorkforceFTE) * 100, NULL)) AS TeachingAssistant
     , Avg(IIF(c.WorkforceFTE > 0.0 AND c.NonClassroomSupportStaffFTE != 0, (c.NonClassroomSupportStaffFTE / c.WorkforceFTE) * 100, NULL)) AS NonClassroomSupportStaff
     , Avg(IIF(c.WorkforceFTE > 0.0 AND c.AuxiliaryStaffFTE != 0, (c.AuxiliaryStaffFTE / c.WorkforceFTE) * 100, NULL)) AS AuxiliaryStaff
     , Avg(NULLIF(c.PercentTeacherWithQualifiedStatus, 0)) AS PercentTeacherWithQualifiedStatus
FROM ComparatorSet cs
         CROSS APPLY OPENJSON(cs.Pupil) WITH (ComparatorURN nvarchar(6) '$') j
         INNER JOIN NonFinancial c
                    ON c.RunType = 'default'
                        AND c.RunId = cs.RunId
                        AND c.URN = j.ComparatorURN
WHERE cs.RunType = 'default'
GROUP BY cs.URN
       , cs.RunId
GO

DROP VIEW IF EXISTS VW_CensusSchoolDefaultComparatorAvePupilsPerStaffRole
GO

CREATE VIEW VW_CensusSchoolDefaultComparatorAvePupilsPerStaffRole AS
SELECT cs.URN
     , cs.RunId
     , Avg(c.TotalPupils) AS TotalPupils
     , Avg(IIF(c.WorkforceFTE > 0.0 AND c.TotalPupils != 0, c.TotalPupils / c.WorkforceFTE, NULL)) AS Workforce
     , Avg(IIF(c.WorkforceHeadcount > 0.0 AND c.TotalPupils != 0, c.TotalPupils / c.WorkforceHeadcount, NULL)) AS WorkforceHeadcount
     , Avg(IIF(c.TeachersFTE > 0.0 AND c.TotalPupils != 0, c.TotalPupils / c.TeachersFTE, NULL)) AS Teachers
     , Avg(IIF(c.SeniorLeadershipFTE > 0.0 AND c.TotalPupils != 0, c.TotalPupils / c.SeniorLeadershipFTE, NULL)) AS SeniorLeadership
     , Avg(IIF(c.TeachingAssistantFTE > 0.0 AND c.TotalPupils != 0, c.TotalPupils / c.TeachingAssistantFTE, NULL)) AS TeachingAssistant
     , Avg(IIF(c.NonClassroomSupportStaffFTE > 0.0 AND c.TotalPupils != 0, c.TotalPupils / c.NonClassroomSupportStaffFTE, NULL)) AS NonClassroomSupportStaff
     , Avg(IIF(c.AuxiliaryStaffFTE > 0.0 AND c.TotalPupils != 0, c.TotalPupils / c.AuxiliaryStaffFTE, NULL)) AS AuxiliaryStaff
     , Avg(NULLIF(c.PercentTeacherWithQualifiedStatus, 0)) AS PercentTeacherWithQualifiedStatus
FROM ComparatorSet cs
         CROSS APPLY OPENJSON(cs.Pupil) WITH (ComparatorURN nvarchar(6) '$') j
         INNER JOIN NonFinancial c
                    ON c.RunType = 'default'
                        AND c.RunId = cs.RunId
                        AND c.URN = j.ComparatorURN
WHERE cs.RunType = 'default'
GROUP BY cs.URN
       , cs.RunId
GO
