DROP INDEX IF EXISTS School_LACode ON dbo.School;
DROP INDEX IF EXISTS IX_School_LACode_FinanceType_OverallPhase ON dbo.School;
GO

CREATE NONCLUSTERED INDEX IX_School_LACode_FinanceType_OverallPhase
    ON dbo.School (LACode, FinanceType, OverallPhase)
    INCLUDE (SchoolName, LAName, TrustCompanyNumber, FederationLeadURN, NurseryProvision, SixthFormProvision, SpecialClassProvision);
GO

DROP INDEX IF EXISTS School_TrustCompanyNumber ON dbo.School;
DROP INDEX IF EXISTS IX_School_TrustCompanyNumber_OverallPhase ON dbo.School;
GO

CREATE NONCLUSTERED INDEX IX_School_TrustCompanyNumber_OverallPhase
    ON dbo.School (TrustCompanyNumber, OverallPhase)
    INCLUDE (SchoolName, FinanceType, LACode, LAName, FederationLeadURN, NurseryProvision, SixthFormProvision, SpecialClassProvision);
GO
