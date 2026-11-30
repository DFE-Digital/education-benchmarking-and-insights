DROP VIEW IF EXISTS VW_SchoolSeniorLeadershipActual
GO

CREATE VIEW VW_SchoolSeniorLeadershipActual AS
SELECT f.RunId,
       f.RunType,
       f.URN,
       s.SchoolName,
       s.LAName,
       f.TotalPupils,
       f.SeniorLeadershipFTE AS 'SeniorLeadership',
       f.HeadTeacherFTE AS 'HeadTeacher',
       f.DeputyHeadTeacherFTE AS 'DeputyHeadTeacher',
       f.AssistantHeadTeacherFTE AS 'AssistantHeadTeacher',
       f.LeadershipNonTeacherFTE AS 'LeadershipNonTeacher'
FROM NonFinancial f
         LEFT JOIN School s ON s.URN = f.URN
GO

DROP VIEW IF EXISTS VW_SchoolSeniorLeadershipPercentWorkforce
GO

CREATE VIEW VW_SchoolSeniorLeadershipPercentWorkforce AS
SELECT f.RunId,
       f.RunType,
       f.URN,
       s.SchoolName,
       s.LAName,
       f.TotalPupils,
       IIF(f.WorkforceFTE > 0.0, (f.SeniorLeadershipFTE / f.WorkforceFTE) * 100, NULL) AS 'SeniorLeadership',
       IIF(f.WorkforceFTE > 0.0, (f.HeadTeacherFTE / f.WorkforceFTE) * 100, NULL) AS 'HeadTeacher',
       IIF(f.WorkforceFTE > 0.0, (f.DeputyHeadTeacherFTE / f.WorkforceFTE) * 100, NULL) AS 'DeputyHeadTeacher',
       IIF(f.WorkforceFTE > 0.0, (f.AssistantHeadTeacherFTE / f.WorkforceFTE) * 100, NULL) AS 'AssistantHeadTeacher',
       IIF(f.WorkforceFTE > 0.0, (f.LeadershipNonTeacherFTE / f.WorkforceFTE) * 100, NULL) AS 'LeadershipNonTeacher'
FROM NonFinancial f
         LEFT JOIN School s ON s.URN = f.URN
GO

DROP VIEW IF EXISTS VW_SchoolSeniorLeadershipDefaultActual
GO

CREATE VIEW VW_SchoolSeniorLeadershipDefaultActual AS
SELECT f.RunId,
       f.URN,
       s.SchoolName,
       s.LAName,
       f.TotalPupils,
       f.SeniorLeadershipFTE AS 'SeniorLeadership',
       f.HeadTeacherFTE AS 'Headteacher',
       f.DeputyHeadTeacherFTE AS 'DeputyHeadTeacher',
       f.AssistantHeadTeacherFTE AS 'AssistantHeadTeacher',
       f.LeadershipNonTeacherFTE AS 'LeadershipNonTeacher'
FROM NonFinancial f
         LEFT JOIN School s ON s.URN = f.URN
WHERE f.RunType = 'default'
GO

DROP VIEW IF EXISTS VW_SchoolSeniorLeadershipDefaultPercentWorkforce
GO

CREATE VIEW VW_SchoolSeniorLeadershipDefaultPercentWorkforce AS
SELECT f.RunId,
       f.URN,
       s.SchoolName,
       s.LAName,
       f.TotalPupils,
       IIF(f.WorkforceFTE > 0.0, (f.SeniorLeadershipFTE / f.WorkforceFTE) * 100, NULL) AS 'SeniorLeadership',
       IIF(f.WorkforceFTE > 0.0, (f.HeadTeacherFTE / f.WorkforceFTE) * 100, NULL) AS 'Headteacher',
       IIF(f.WorkforceFTE > 0.0, (f.DeputyHeadTeacherFTE / f.WorkforceFTE) * 100, NULL) AS 'DeputyHeadTeacher',
       IIF(f.WorkforceFTE > 0.0, (f.AssistantHeadTeacherFTE / f.WorkforceFTE) * 100, NULL) AS 'AssistantHeadTeacher',
       IIF(f.WorkforceFTE > 0.0, (f.LeadershipNonTeacherFTE / f.WorkforceFTE) * 100, NULL) AS 'LeadershipNonTeacher'
FROM NonFinancial f
         LEFT JOIN School s ON s.URN = f.URN
WHERE f.RunType = 'default'
GO

DROP VIEW IF EXISTS VW_SchoolSeniorLeadershipCurrentDefaultActual
GO

CREATE VIEW VW_SchoolSeniorLeadershipCurrentDefaultActual AS
SELECT f.URN,
       s.SchoolName,
       s.LAName,
       f.TotalPupils,
       f.SeniorLeadershipFTE AS 'SeniorLeadership',
       f.HeadTeacherFTE AS 'Headteacher',
       f.DeputyHeadTeacherFTE AS 'DeputyHeadTeacher',
       f.AssistantHeadTeacherFTE AS 'AssistantHeadTeacher',
       f.LeadershipNonTeacherFTE AS 'LeadershipNonTeacher'
FROM NonFinancial f
         LEFT JOIN School s ON s.URN = f.URN
WHERE f.RunType = 'default'
  AND f.RunId = (SELECT Value FROM Parameters WHERE Name = 'CurrentYear')
GO

DROP VIEW IF EXISTS VW_SchoolSeniorLeadershipCurrentDefaultPercentWorkforce
GO

CREATE VIEW VW_SchoolSeniorLeadershipCurrentDefaultPercentWorkforce AS
SELECT f.URN,
       s.SchoolName,
       s.LAName,
       f.TotalPupils,
       IIF(f.WorkforceFTE > 0.0, (f.SeniorLeadershipFTE / f.WorkforceFTE) * 100, NULL) AS 'SeniorLeadership',
       IIF(f.WorkforceFTE > 0.0, (f.HeadTeacherFTE / f.WorkforceFTE) * 100, NULL) AS 'Headteacher',
       IIF(f.WorkforceFTE > 0.0, (f.DeputyHeadTeacherFTE / f.WorkforceFTE) * 100, NULL) AS 'DeputyHeadTeacher',
       IIF(f.WorkforceFTE > 0.0, (f.AssistantHeadTeacherFTE / f.WorkforceFTE) * 100, NULL) AS 'AssistantHeadTeacher',
       IIF(f.WorkforceFTE > 0.0, (f.LeadershipNonTeacherFTE / f.WorkforceFTE) * 100, NULL) AS 'LeadershipNonTeacher'
FROM NonFinancial f
         LEFT JOIN School s ON s.URN = f.URN
WHERE f.RunType = 'default'
  AND f.RunId = (SELECT Value FROM Parameters WHERE Name = 'CurrentYear')
GO
