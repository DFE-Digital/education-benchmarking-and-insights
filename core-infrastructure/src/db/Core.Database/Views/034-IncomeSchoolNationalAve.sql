DROP VIEW IF EXISTS VW_IncomeSchoolDefaultNationalAveActual
GO

CREATE VIEW VW_IncomeSchoolDefaultNationalAveActual AS
SELECT RunId, OverallPhase, FinanceType, TotalIncome, TotalGrantFunding, TotalSelfGeneratedFunding, DirectRevenueFinancing, DirectGrants, PrePost16Funding, OtherDfeGrants, OtherIncomeGrants, GovernmentSource, CommunityGrants, Academies, IncomeFacilitiesServices, IncomeCateringServices, DonationsVoluntaryFunds, ReceiptsSupplyTeacherInsuranceClaims, InvestmentIncome, OtherSelfGeneratedIncome
FROM dbo.SchoolIncomeNationalAve
WHERE Dimension = N'Actual'
GO

DROP VIEW IF EXISTS VW_IncomeSchoolDefaultNationalAvePercentExpenditure
GO

CREATE VIEW VW_IncomeSchoolDefaultNationalAvePercentExpenditure AS
SELECT RunId, OverallPhase, FinanceType, TotalIncome, TotalGrantFunding, TotalSelfGeneratedFunding, DirectRevenueFinancing, DirectGrants, PrePost16Funding, OtherDfeGrants, OtherIncomeGrants, GovernmentSource, CommunityGrants, Academies, IncomeFacilitiesServices, IncomeCateringServices, DonationsVoluntaryFunds, ReceiptsSupplyTeacherInsuranceClaims, InvestmentIncome, OtherSelfGeneratedIncome
FROM dbo.SchoolIncomeNationalAve
WHERE Dimension = N'PercentExpenditure'
GO

DROP VIEW IF EXISTS VW_IncomeSchoolDefaultNationalAvePercentIncome
GO

CREATE VIEW VW_IncomeSchoolDefaultNationalAvePercentIncome AS
SELECT RunId, OverallPhase, FinanceType, TotalIncome, TotalGrantFunding, TotalSelfGeneratedFunding, DirectRevenueFinancing, DirectGrants, PrePost16Funding, OtherDfeGrants, OtherIncomeGrants, GovernmentSource, CommunityGrants, Academies, IncomeFacilitiesServices, IncomeCateringServices, DonationsVoluntaryFunds, ReceiptsSupplyTeacherInsuranceClaims, InvestmentIncome, OtherSelfGeneratedIncome
FROM dbo.SchoolIncomeNationalAve
WHERE Dimension = N'PercentIncome'
GO

DROP VIEW IF EXISTS VW_IncomeSchoolDefaultNationalAvePerUnit
GO

CREATE VIEW VW_IncomeSchoolDefaultNationalAvePerUnit AS
SELECT RunId, OverallPhase, FinanceType, TotalIncome, TotalGrantFunding, TotalSelfGeneratedFunding, DirectRevenueFinancing, DirectGrants, PrePost16Funding, OtherDfeGrants, OtherIncomeGrants, GovernmentSource, CommunityGrants, Academies, IncomeFacilitiesServices, IncomeCateringServices, DonationsVoluntaryFunds, ReceiptsSupplyTeacherInsuranceClaims, InvestmentIncome, OtherSelfGeneratedIncome
FROM dbo.SchoolIncomeNationalAve
WHERE Dimension = N'PerUnit'
GO
