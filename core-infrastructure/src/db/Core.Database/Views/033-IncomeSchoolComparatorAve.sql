DROP VIEW IF EXISTS VW_IncomeSchoolDefaultComparatorAveActual
GO

CREATE VIEW VW_IncomeSchoolDefaultComparatorAveActual AS
SELECT URN, RunId, TotalIncome, TotalGrantFunding, TotalSelfGeneratedFunding, DirectRevenueFinancing, DirectGrants, PrePost16Funding, OtherDfeGrants, OtherIncomeGrants, GovernmentSource, CommunityGrants, Academies, IncomeFacilitiesServices, IncomeCateringServices, DonationsVoluntaryFunds, ReceiptsSupplyTeacherInsuranceClaims, InvestmentIncome, OtherSelfGeneratedIncome
FROM dbo.SchoolIncomeComparatorAve
WHERE Dimension = N'Actual'
GO

DROP VIEW IF EXISTS VW_IncomeSchoolDefaultComparatorAvePercentExpenditure
GO

CREATE VIEW VW_IncomeSchoolDefaultComparatorAvePercentExpenditure AS
SELECT URN, RunId, TotalIncome, TotalGrantFunding, TotalSelfGeneratedFunding, DirectRevenueFinancing, DirectGrants, PrePost16Funding, OtherDfeGrants, OtherIncomeGrants, GovernmentSource, CommunityGrants, Academies, IncomeFacilitiesServices, IncomeCateringServices, DonationsVoluntaryFunds, ReceiptsSupplyTeacherInsuranceClaims, InvestmentIncome, OtherSelfGeneratedIncome
FROM dbo.SchoolIncomeComparatorAve
WHERE Dimension = N'PercentExpenditure'
GO

DROP VIEW IF EXISTS VW_IncomeSchoolDefaultComparatorAvePercentIncome
GO

CREATE VIEW VW_IncomeSchoolDefaultComparatorAvePercentIncome AS
SELECT URN, RunId, TotalIncome, TotalGrantFunding, TotalSelfGeneratedFunding, DirectRevenueFinancing, DirectGrants, PrePost16Funding, OtherDfeGrants, OtherIncomeGrants, GovernmentSource, CommunityGrants, Academies, IncomeFacilitiesServices, IncomeCateringServices, DonationsVoluntaryFunds, ReceiptsSupplyTeacherInsuranceClaims, InvestmentIncome, OtherSelfGeneratedIncome
FROM dbo.SchoolIncomeComparatorAve
WHERE Dimension = N'PercentIncome'
GO

DROP VIEW IF EXISTS VW_IncomeSchoolDefaultComparatorAvePerUnit
GO

CREATE VIEW VW_IncomeSchoolDefaultComparatorAvePerUnit AS
SELECT URN, RunId, TotalIncome, TotalGrantFunding, TotalSelfGeneratedFunding, DirectRevenueFinancing, DirectGrants, PrePost16Funding, OtherDfeGrants, OtherIncomeGrants, GovernmentSource, CommunityGrants, Academies, IncomeFacilitiesServices, IncomeCateringServices, DonationsVoluntaryFunds, ReceiptsSupplyTeacherInsuranceClaims, InvestmentIncome, OtherSelfGeneratedIncome
FROM dbo.SchoolIncomeComparatorAve
WHERE Dimension = N'PerUnit'
GO
