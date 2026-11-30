DROP VIEW IF EXISTS VW_LocalAuthorityEducationHealthCarePlans
GO

CREATE VIEW VW_LocalAuthorityEducationHealthCarePlans
AS
    SELECT RunId,
        RunType,
        LaCode,
        Population2To18,
        TotalPupils,
        EHCPTotal AS Total,
        EHCPMainstream AS Mainstream,
        EHCPResourced AS Resourced,
        EHCPSpecial AS Special,
        EHCPIndependent AS Independent,
        EHCPHospital AS Hospital,
        EHCPPost16 AS Post16,
        EHCPOther AS Other
    FROM LocalAuthorityNonFinancial
GO

DROP VIEW IF EXISTS VW_LocalAuthorityEducationHealthCarePlansPerPopulation
GO

CREATE VIEW VW_LocalAuthorityEducationHealthCarePlansPerPopulation
AS
    SELECT RunId,
        RunType,
        LaCode,
        Population2To18,
        TotalPupils,
        IIF(Population2To18 > 0.0, EHCPTotal / (Population2To18 / 1000), NULL) AS Total,
        IIF(Population2To18 > 0.0, EHCPMainstream / (Population2To18 / 1000), NULL) AS Mainstream,
        IIF(Population2To18 > 0.0, EHCPResourced / (Population2To18 / 1000), NULL) AS Resourced,
        IIF(Population2To18 > 0.0, EHCPSpecial / (Population2To18 / 1000), NULL) AS Special,
        IIF(Population2To18 > 0.0, EHCPIndependent / (Population2To18 / 1000), NULL) AS Independent,
        IIF(Population2To18 > 0.0, EHCPHospital / (Population2To18 / 1000), NULL) AS Hospital,
        IIF(Population2To18 > 0.0, EHCPPost16 / (Population2To18 / 1000), NULL) AS Post16,
        IIF(Population2To18 > 0.0, EHCPOther / (Population2To18 / 1000), NULL) AS Other
    FROM LocalAuthorityNonFinancial
GO

DROP VIEW IF EXISTS VW_LocalAuthorityEducationHealthCarePlansPerPupil
GO

CREATE VIEW VW_LocalAuthorityEducationHealthCarePlansPerPupil
AS
    SELECT RunId,
           RunType,
           LaCode,
           Population2To18,
           TotalPupils,
           IIF(TotalPupils > 0.0, EHCPTotal / (TotalPupils / 1000), NULL) AS Total,
           IIF(TotalPupils > 0.0, EHCPMainstream / (TotalPupils / 1000), NULL) AS Mainstream,
           IIF(TotalPupils > 0.0, EHCPResourced / (TotalPupils / 1000), NULL) AS Resourced,
           IIF(TotalPupils > 0.0, EHCPSpecial / (TotalPupils / 1000), NULL) AS Special,
           IIF(TotalPupils > 0.0, EHCPIndependent / (TotalPupils / 1000), NULL) AS Independent,
           IIF(TotalPupils > 0.0, EHCPHospital / (TotalPupils / 1000), NULL) AS Hospital,
           IIF(TotalPupils > 0.0, EHCPPost16 / (TotalPupils / 1000), NULL) AS Post16,
           IIF(TotalPupils > 0.0, EHCPOther / (TotalPupils / 1000), NULL) AS Other
    FROM LocalAuthorityNonFinancial
GO

DROP VIEW IF EXISTS VW_LocalAuthorityEducationHealthCarePlansDefaultActual
GO

CREATE VIEW VW_LocalAuthorityEducationHealthCarePlansDefaultActual
AS
    SELECT RunId,
        RunType,
        LaCode,
        Population2To18,
        TotalPupils,
        EHCPTotal AS Total,
        EHCPMainstream AS Mainstream,
        EHCPResourced AS Resourced,
        EHCPSpecial AS Special,
        EHCPIndependent AS Independent,
        EHCPHospital AS Hospital,
        EHCPPost16 AS Post16,
        EHCPOther AS Other
    FROM LocalAuthorityNonFinancial
    WHERE RunType = 'default'
GO

DROP VIEW IF EXISTS VW_LocalAuthorityEducationHealthCarePlansDefaultPerPopulation
GO

CREATE VIEW VW_LocalAuthorityEducationHealthCarePlansDefaultPerPopulation
AS
    SELECT RunId,
        RunType,
        LaCode,
        Population2To18,
        TotalPupils,
        IIF(Population2To18 > 0.0, EHCPTotal / (Population2To18 / 1000), NULL) AS Total,
        IIF(Population2To18 > 0.0, EHCPMainstream / (Population2To18 / 1000), NULL) AS Mainstream,
        IIF(Population2To18 > 0.0, EHCPResourced / (Population2To18 / 1000), NULL) AS Resourced,
        IIF(Population2To18 > 0.0, EHCPSpecial / (Population2To18 / 1000), NULL) AS Special,
        IIF(Population2To18 > 0.0, EHCPIndependent / (Population2To18 / 1000), NULL) AS Independent,
        IIF(Population2To18 > 0.0, EHCPHospital / (Population2To18 / 1000), NULL) AS Hospital,
        IIF(Population2To18 > 0.0, EHCPPost16 / (Population2To18 / 1000), NULL) AS Post16,
        IIF(Population2To18 > 0.0, EHCPOther / (Population2To18 / 1000), NULL) AS Other
    FROM LocalAuthorityNonFinancial
    WHERE RunType = 'default'
GO

DROP VIEW IF EXISTS VW_LocalAuthorityEducationHealthCarePlansDefaultPerPupil
GO

CREATE VIEW VW_LocalAuthorityEducationHealthCarePlansDefaultPerPupil
AS
    SELECT RunId,
           RunType,
           LaCode,
           Population2To18,
           TotalPupils,
           IIF(TotalPupils > 0.0, EHCPTotal / (TotalPupils / 1000), NULL) AS Total,
           IIF(TotalPupils > 0.0, EHCPMainstream / (TotalPupils / 1000), NULL) AS Mainstream,
           IIF(TotalPupils > 0.0, EHCPResourced / (TotalPupils / 1000), NULL) AS Resourced,
           IIF(TotalPupils > 0.0, EHCPSpecial / (TotalPupils / 1000), NULL) AS Special,
           IIF(TotalPupils > 0.0, EHCPIndependent / (TotalPupils / 1000), NULL) AS Independent,
           IIF(TotalPupils > 0.0, EHCPHospital / (TotalPupils / 1000), NULL) AS Hospital,
           IIF(TotalPupils > 0.0, EHCPPost16 / (TotalPupils / 1000), NULL) AS Post16,
           IIF(TotalPupils > 0.0, EHCPOther / (TotalPupils / 1000), NULL) AS Other
    FROM LocalAuthorityNonFinancial
    WHERE RunType = 'default'
GO

DROP VIEW IF EXISTS VW_LocalAuthorityEducationHealthCarePlansDefaultCurrentActual
GO

CREATE VIEW VW_LocalAuthorityEducationHealthCarePlansDefaultCurrentActual
AS
    SELECT c.RunId,
        c.RunType,
        c.LaCode,
        c.Population2To18,
        c.TotalPupils,
        c.EHCPTotal AS Total,
        c.EHCPMainstream AS Mainstream,
        c.EHCPResourced AS Resourced,
        c.EHCPSpecial AS Special,
        c.EHCPIndependent AS Independent,
        c.EHCPHospital AS Hospital,
        c.EHCPPost16 AS Post16,
        c.EHCPOther AS Other,
        l.Name
    FROM LocalAuthority l
        INNER JOIN LocalAuthorityNonFinancial c ON c.LaCode = l.Code
    WHERE c.RunType = 'default'
      AND c.RunId = (SELECT Value FROM Parameters WHERE Name = 'CurrentYear')
GO

DROP VIEW IF EXISTS VW_LocalAuthorityEducationHealthCarePlansDefaultCurrentPerPopulation
GO

CREATE VIEW VW_LocalAuthorityEducationHealthCarePlansDefaultCurrentPerPopulation
AS
    SELECT c.RunId,
        c.RunType,
        c.LaCode,
        c.Population2To18,
        c.TotalPupils,
        IIF(c.Population2To18 > 0.0, c.EHCPTotal / (c.Population2To18 / 1000), NULL) AS Total,
        IIF(c.Population2To18 > 0.0, c.EHCPMainstream / (c.Population2To18 / 1000), NULL) AS Mainstream,
        IIF(c.Population2To18 > 0.0, c.EHCPResourced / (c.Population2To18 / 1000), NULL) AS Resourced,
        IIF(c.Population2To18 > 0.0, c.EHCPSpecial / (c.Population2To18 / 1000), NULL) AS Special,
        IIF(c.Population2To18 > 0.0, c.EHCPIndependent / (c.Population2To18 / 1000), NULL) AS Independent,
        IIF(c.Population2To18 > 0.0, c.EHCPHospital / (c.Population2To18 / 1000), NULL) AS Hospital,
        IIF(c.Population2To18 > 0.0, c.EHCPPost16 / (c.Population2To18 / 1000), NULL) AS Post16,
        IIF(c.Population2To18 > 0.0, c.EHCPOther / (c.Population2To18 / 1000), NULL) AS Other,
        l.Name
    FROM LocalAuthority l
        INNER JOIN LocalAuthorityNonFinancial c ON c.LaCode = l.Code
    WHERE c.RunType = 'default'
      AND c.RunId = (SELECT Value FROM Parameters WHERE Name = 'CurrentYear')
GO

DROP VIEW IF EXISTS VW_LocalAuthorityEducationHealthCarePlansDefaultCurrentPerPupil
GO

CREATE VIEW VW_LocalAuthorityEducationHealthCarePlansDefaultCurrentPerPupil
AS
    SELECT c.RunId,
           c.RunType,
           c.LaCode,
           c.Population2To18,
           c.TotalPupils,
           IIF(c.TotalPupils > 0.0, c.EHCPTotal / (c.TotalPupils / 1000), NULL) AS Total,
           IIF(c.TotalPupils > 0.0, c.EHCPMainstream / (c.TotalPupils / 1000), NULL) AS Mainstream,
           IIF(c.TotalPupils > 0.0, c.EHCPResourced / (c.TotalPupils / 1000), NULL) AS Resourced,
           IIF(c.TotalPupils > 0.0, c.EHCPSpecial / (c.TotalPupils / 1000), NULL) AS Special,
           IIF(c.TotalPupils > 0.0, c.EHCPIndependent / (c.TotalPupils / 1000), NULL) AS Independent,
           IIF(c.TotalPupils > 0.0, c.EHCPHospital / (c.TotalPupils / 1000), NULL) AS Hospital,
           IIF(c.TotalPupils > 0.0, c.EHCPPost16 / (c.TotalPupils / 1000), NULL) AS Post16,
           IIF(c.TotalPupils > 0.0, c.EHCPOther / (c.TotalPupils / 1000), NULL) AS Other,
           l.Name
    FROM LocalAuthority l
        INNER JOIN LocalAuthorityNonFinancial c ON c.LaCode = l.Code
    WHERE c.RunType = 'default'
      AND c.RunId = (SELECT Value FROM Parameters WHERE Name = 'CurrentYear')
GO
