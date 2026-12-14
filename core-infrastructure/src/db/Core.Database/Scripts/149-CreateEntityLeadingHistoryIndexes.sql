DROP INDEX IF EXISTS Financial_RunType_URN ON dbo.Financial;
DROP INDEX IF EXISTS IX_Financial_RunType_URN_RunId ON dbo.Financial;
GO

CREATE NONCLUSTERED INDEX IX_Financial_RunType_URN_RunId
    ON dbo.Financial (RunType, URN, RunId);
GO

DROP INDEX IF EXISTS NonFinancial_RunType_URN ON dbo.NonFinancial;
DROP INDEX IF EXISTS IX_NonFinancial_RunType_URN_RunId ON dbo.NonFinancial;
GO

CREATE NONCLUSTERED INDEX IX_NonFinancial_RunType_URN_RunId
    ON dbo.NonFinancial (RunType, URN, RunId);
GO

DROP INDEX IF EXISTS IX_TrustFinancial_RunType_CompanyNumber_RunId ON dbo.TrustFinancial;
GO

CREATE NONCLUSTERED INDEX IX_TrustFinancial_RunType_CompanyNumber_RunId
    ON dbo.TrustFinancial (RunType, CompanyNumber, RunId);
GO

DROP INDEX IF EXISTS IX_LocalAuthorityFinancial_RunType_LaCode_RunId ON dbo.LocalAuthorityFinancial;
GO

CREATE NONCLUSTERED INDEX IX_LocalAuthorityFinancial_RunType_LaCode_RunId
    ON dbo.LocalAuthorityFinancial (RunType, LaCode, RunId);
GO

DROP INDEX IF EXISTS ComparatorSet_RunType_URN ON dbo.ComparatorSet;
DROP INDEX IF EXISTS IX_ComparatorSet_RunType_URN_RunId ON dbo.ComparatorSet;
GO

CREATE NONCLUSTERED INDEX IX_ComparatorSet_RunType_URN_RunId
    ON dbo.ComparatorSet (RunType, URN, RunId)
    INCLUDE (Pupil, Building);
GO
