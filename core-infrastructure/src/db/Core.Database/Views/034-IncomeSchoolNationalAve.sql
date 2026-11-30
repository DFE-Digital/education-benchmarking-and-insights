DROP VIEW IF EXISTS VW_IncomeSchoolDefaultNationalAveActual
GO

CREATE VIEW VW_IncomeSchoolDefaultNationalAveActual AS
SELECT RunId
     , OverallPhase
     , FinanceType
     , Avg(CASE WHEN TotalIncome > 0 THEN TotalIncome END) AS 'TotalIncome'
     , Avg(CASE WHEN TotalGrantFunding > 0 THEN TotalGrantFunding END) AS 'TotalGrantFunding'
     , Avg(CASE WHEN TotalSelfGeneratedFunding > 0 THEN TotalSelfGeneratedFunding END) AS 'TotalSelfGeneratedFunding'
     , Avg(CASE WHEN DirectRevenueFinancing > 0 THEN DirectRevenueFinancing END) AS 'DirectRevenueFinancing'
     , Avg(CASE WHEN DirectGrants > 0 THEN DirectGrants END) AS 'DirectGrants'
     , Avg(CASE WHEN PrePost16Funding > 0 THEN PrePost16Funding END) AS 'PrePost16Funding'
     , Avg(CASE WHEN OtherDfeGrants > 0 THEN OtherDfeGrants END) AS 'OtherDfeGrants'
     , Avg(CASE WHEN OtherIncomeGrants > 0 THEN OtherIncomeGrants END) AS 'OtherIncomeGrants'
     , Avg(CASE WHEN GovernmentSource > 0 THEN GovernmentSource END) AS 'GovernmentSource'
     , Avg(CASE WHEN CommunityGrants > 0 THEN CommunityGrants END) AS 'CommunityGrants'
     , Avg(CASE WHEN Academies > 0 THEN Academies END) AS 'Academies'
     , Avg(CASE WHEN IncomeFacilitiesServices > 0 THEN IncomeFacilitiesServices END) AS 'IncomeFacilitiesServices'
     , Avg(CASE WHEN IncomeCateringServices > 0 THEN IncomeCateringServices END) AS 'IncomeCateringServices'
     , Avg(CASE WHEN DonationsVoluntaryFunds > 0 THEN DonationsVoluntaryFunds END) AS 'DonationsVoluntaryFunds'
     , Avg(CASE WHEN ReceiptsSupplyTeacherInsuranceClaims > 0 THEN ReceiptsSupplyTeacherInsuranceClaims END) AS 'ReceiptsSupplyTeacherInsuranceClaims'
     , Avg(CASE WHEN InvestmentIncome > 0 THEN InvestmentIncome END) AS 'InvestmentIncome'
     , Avg(CASE WHEN OtherSelfGeneratedIncome > 0 THEN OtherSelfGeneratedIncome END) AS 'OtherSelfGeneratedIncome'
FROM Financial
WHERE RunType = 'default'
GROUP BY RunId
       , FinanceType
       , OverallPhase
GO

DROP VIEW IF EXISTS VW_IncomeSchoolDefaultNationalAvePercentExpenditure
GO

CREATE VIEW VW_IncomeSchoolDefaultNationalAvePercentExpenditure AS
SELECT RunId
     , OverallPhase
     , FinanceType
     , Avg(CASE WHEN (TotalExpenditure > 0 AND TotalIncome > 0) OR (TotalExpenditure < 0 AND TotalIncome < 0) THEN (TotalIncome / TotalExpenditure) * 100 END) AS 'TotalIncome'
     , Avg(CASE WHEN (TotalExpenditure > 0 AND TotalGrantFunding > 0) OR (TotalExpenditure < 0 AND TotalGrantFunding < 0) THEN (TotalGrantFunding / TotalExpenditure) * 100 END) AS 'TotalGrantFunding'
     , Avg(CASE WHEN (TotalExpenditure > 0 AND TotalSelfGeneratedFunding > 0) OR (TotalExpenditure < 0 AND TotalSelfGeneratedFunding < 0) THEN (TotalSelfGeneratedFunding / TotalExpenditure) * 100 END) AS 'TotalSelfGeneratedFunding'
     , Avg(CASE WHEN (TotalExpenditure > 0 AND DirectRevenueFinancing > 0) OR (TotalExpenditure < 0 AND DirectRevenueFinancing < 0) THEN (DirectRevenueFinancing / TotalExpenditure) * 100 END) AS 'DirectRevenueFinancing'
     , Avg(CASE WHEN (TotalExpenditure > 0 AND DirectGrants > 0) OR (TotalExpenditure < 0 AND DirectGrants < 0) THEN (DirectGrants / TotalExpenditure) * 100 END) AS 'DirectGrants'
     , Avg(CASE WHEN (TotalExpenditure > 0 AND PrePost16Funding > 0) OR (TotalExpenditure < 0 AND PrePost16Funding < 0) THEN (PrePost16Funding / TotalExpenditure) * 100 END) AS 'PrePost16Funding'
     , Avg(CASE WHEN (TotalExpenditure > 0 AND OtherDfeGrants > 0) OR (TotalExpenditure < 0 AND OtherDfeGrants < 0) THEN (OtherDfeGrants / TotalExpenditure) * 100 END) AS 'OtherDfeGrants'
     , Avg(CASE WHEN (TotalExpenditure > 0 AND OtherIncomeGrants > 0) OR (TotalExpenditure < 0 AND OtherIncomeGrants < 0) THEN (OtherIncomeGrants / TotalExpenditure) * 100 END) AS 'OtherIncomeGrants'
     , Avg(CASE WHEN (TotalExpenditure > 0 AND GovernmentSource > 0) OR (TotalExpenditure < 0 AND GovernmentSource < 0) THEN (GovernmentSource / TotalExpenditure) * 100 END) AS 'GovernmentSource'
     , Avg(CASE WHEN (TotalExpenditure > 0 AND CommunityGrants > 0) OR (TotalExpenditure < 0 AND CommunityGrants < 0) THEN (CommunityGrants / TotalExpenditure) * 100 END) AS 'CommunityGrants'
     , Avg(CASE WHEN (TotalExpenditure > 0 AND Academies > 0) OR (TotalExpenditure < 0 AND Academies < 0) THEN (Academies / TotalExpenditure) * 100 END) AS 'Academies'
     , Avg(CASE WHEN (TotalExpenditure > 0 AND IncomeFacilitiesServices > 0) OR (TotalExpenditure < 0 AND IncomeFacilitiesServices < 0) THEN (IncomeFacilitiesServices / TotalExpenditure) * 100 END) AS 'IncomeFacilitiesServices'
     , Avg(CASE WHEN (TotalExpenditure > 0 AND IncomeCateringServices > 0) OR (TotalExpenditure < 0 AND IncomeCateringServices < 0) THEN (IncomeCateringServices / TotalExpenditure) * 100 END) AS 'IncomeCateringServices'
     , Avg(CASE WHEN (TotalExpenditure > 0 AND DonationsVoluntaryFunds > 0) OR (TotalExpenditure < 0 AND DonationsVoluntaryFunds < 0) THEN (DonationsVoluntaryFunds / TotalExpenditure) * 100 END) AS 'DonationsVoluntaryFunds'
     , Avg(CASE WHEN (TotalExpenditure > 0 AND ReceiptsSupplyTeacherInsuranceClaims > 0) OR (TotalExpenditure < 0 AND ReceiptsSupplyTeacherInsuranceClaims < 0) THEN (ReceiptsSupplyTeacherInsuranceClaims / TotalExpenditure) * 100 END) AS 'ReceiptsSupplyTeacherInsuranceClaims'
     , Avg(CASE WHEN (TotalExpenditure > 0 AND InvestmentIncome > 0) OR (TotalExpenditure < 0 AND InvestmentIncome < 0) THEN (InvestmentIncome / TotalExpenditure) * 100 END) AS 'InvestmentIncome'
     , Avg(CASE WHEN (TotalExpenditure > 0 AND OtherSelfGeneratedIncome > 0) OR (TotalExpenditure < 0 AND OtherSelfGeneratedIncome < 0) THEN (OtherSelfGeneratedIncome / TotalExpenditure) * 100 END) AS 'OtherSelfGeneratedIncome'
FROM Financial
WHERE RunType = 'default'
GROUP BY RunId
       , FinanceType
       , OverallPhase
GO

DROP VIEW IF EXISTS VW_IncomeSchoolDefaultNationalAvePercentIncome
GO

CREATE VIEW VW_IncomeSchoolDefaultNationalAvePercentIncome AS
SELECT RunId
     , OverallPhase
     , FinanceType
     , Avg(CASE WHEN TotalIncome != 0 THEN (TotalIncome / TotalIncome) * 100 END) AS 'TotalIncome'
     , Avg(CASE WHEN (TotalIncome > 0 AND TotalGrantFunding > 0) OR (TotalIncome < 0 AND TotalGrantFunding < 0) THEN (TotalGrantFunding / TotalIncome) * 100 END) AS 'TotalGrantFunding'
     , Avg(CASE WHEN (TotalIncome > 0 AND TotalSelfGeneratedFunding > 0) OR (TotalIncome < 0 AND TotalSelfGeneratedFunding < 0) THEN (TotalSelfGeneratedFunding / TotalIncome) * 100 END) AS 'TotalSelfGeneratedFunding'
     , Avg(CASE WHEN (TotalIncome > 0 AND DirectRevenueFinancing > 0) OR (TotalIncome < 0 AND DirectRevenueFinancing < 0) THEN (DirectRevenueFinancing / TotalIncome) * 100 END) AS 'DirectRevenueFinancing'
     , Avg(CASE WHEN (TotalIncome > 0 AND DirectGrants > 0) OR (TotalIncome < 0 AND DirectGrants < 0) THEN (DirectGrants / TotalIncome) * 100 END) AS 'DirectGrants'
     , Avg(CASE WHEN (TotalIncome > 0 AND PrePost16Funding > 0) OR (TotalIncome < 0 AND PrePost16Funding < 0) THEN (PrePost16Funding / TotalIncome) * 100 END) AS 'PrePost16Funding'
     , Avg(CASE WHEN (TotalIncome > 0 AND OtherDfeGrants > 0) OR (TotalIncome < 0 AND OtherDfeGrants < 0) THEN (OtherDfeGrants / TotalIncome) * 100 END) AS 'OtherDfeGrants'
     , Avg(CASE WHEN (TotalIncome > 0 AND OtherIncomeGrants > 0) OR (TotalIncome < 0 AND OtherIncomeGrants < 0) THEN (OtherIncomeGrants / TotalIncome) * 100 END) AS 'OtherIncomeGrants'
     , Avg(CASE WHEN (TotalIncome > 0 AND GovernmentSource > 0) OR (TotalIncome < 0 AND GovernmentSource < 0) THEN (GovernmentSource / TotalIncome) * 100 END) AS 'GovernmentSource'
     , Avg(CASE WHEN (TotalIncome > 0 AND CommunityGrants > 0) OR (TotalIncome < 0 AND CommunityGrants < 0) THEN (CommunityGrants / TotalIncome) * 100 END) AS 'CommunityGrants'
     , Avg(CASE WHEN (TotalIncome > 0 AND Academies > 0) OR (TotalIncome < 0 AND Academies < 0) THEN (Academies / TotalIncome) * 100 END) AS 'Academies'
     , Avg(CASE WHEN (TotalIncome > 0 AND IncomeFacilitiesServices > 0) OR (TotalIncome < 0 AND IncomeFacilitiesServices < 0) THEN (IncomeFacilitiesServices / TotalIncome) * 100 END) AS 'IncomeFacilitiesServices'
     , Avg(CASE WHEN (TotalIncome > 0 AND IncomeCateringServices > 0) OR (TotalIncome < 0 AND IncomeCateringServices < 0) THEN (IncomeCateringServices / TotalIncome) * 100 END) AS 'IncomeCateringServices'
     , Avg(CASE WHEN (TotalIncome > 0 AND DonationsVoluntaryFunds > 0) OR (TotalIncome < 0 AND DonationsVoluntaryFunds < 0) THEN (DonationsVoluntaryFunds / TotalIncome) * 100 END) AS 'DonationsVoluntaryFunds'
     , Avg(CASE WHEN (TotalIncome > 0 AND ReceiptsSupplyTeacherInsuranceClaims > 0) OR (TotalIncome < 0 AND ReceiptsSupplyTeacherInsuranceClaims < 0) THEN (ReceiptsSupplyTeacherInsuranceClaims / TotalIncome) * 100 END) AS 'ReceiptsSupplyTeacherInsuranceClaims'
     , Avg(CASE WHEN (TotalIncome > 0 AND InvestmentIncome > 0) OR (TotalIncome < 0 AND InvestmentIncome < 0) THEN (InvestmentIncome / TotalIncome) * 100 END) AS 'InvestmentIncome'
     , Avg(CASE WHEN (TotalIncome > 0 AND OtherSelfGeneratedIncome > 0) OR (TotalIncome < 0 AND OtherSelfGeneratedIncome < 0) THEN (OtherSelfGeneratedIncome / TotalIncome) * 100 END) AS 'OtherSelfGeneratedIncome'
FROM Financial
WHERE RunType = 'default'
GROUP BY RunId
       , FinanceType
       , OverallPhase
GO

DROP VIEW IF EXISTS VW_IncomeSchoolDefaultNationalAvePerUnit
GO

CREATE VIEW VW_IncomeSchoolDefaultNationalAvePerUnit AS
SELECT RunId
     , OverallPhase
     , FinanceType
     , Avg(CASE WHEN (TotalPupils > 0 AND TotalIncome > 0) OR (TotalPupils < 0 AND TotalIncome < 0) THEN TotalIncome / TotalPupils END) AS 'TotalIncome'
     , Avg(CASE WHEN (TotalPupils > 0 AND TotalGrantFunding > 0) OR (TotalPupils < 0 AND TotalGrantFunding < 0) THEN TotalGrantFunding / TotalPupils END) AS 'TotalGrantFunding'
     , Avg(CASE WHEN (TotalPupils > 0 AND TotalSelfGeneratedFunding > 0) OR (TotalPupils < 0 AND TotalSelfGeneratedFunding < 0) THEN TotalSelfGeneratedFunding / TotalPupils END) AS 'TotalSelfGeneratedFunding'
     , Avg(CASE WHEN (TotalPupils > 0 AND DirectRevenueFinancing > 0) OR (TotalPupils < 0 AND DirectRevenueFinancing < 0) THEN DirectRevenueFinancing / TotalPupils END) AS 'DirectRevenueFinancing'
     , Avg(CASE WHEN (TotalPupils > 0 AND DirectGrants > 0) OR (TotalPupils < 0 AND DirectGrants < 0) THEN DirectGrants / TotalPupils END) AS 'DirectGrants'
     , Avg(CASE WHEN (TotalPupils > 0 AND PrePost16Funding > 0) OR (TotalPupils < 0 AND PrePost16Funding < 0) THEN PrePost16Funding / TotalPupils END) AS 'PrePost16Funding'
     , Avg(CASE WHEN (TotalPupils > 0 AND OtherDfeGrants > 0) OR (TotalPupils < 0 AND OtherDfeGrants < 0) THEN OtherDfeGrants / TotalPupils END) AS 'OtherDfeGrants'
     , Avg(CASE WHEN (TotalPupils > 0 AND OtherIncomeGrants > 0) OR (TotalPupils < 0 AND OtherIncomeGrants < 0) THEN OtherIncomeGrants / TotalPupils END) AS 'OtherIncomeGrants'
     , Avg(CASE WHEN (TotalPupils > 0 AND GovernmentSource > 0) OR (TotalPupils < 0 AND GovernmentSource < 0) THEN GovernmentSource / TotalPupils END) AS 'GovernmentSource'
     , Avg(CASE WHEN (TotalPupils > 0 AND CommunityGrants > 0) OR (TotalPupils < 0 AND CommunityGrants < 0) THEN CommunityGrants / TotalPupils END) AS 'CommunityGrants'
     , Avg(CASE WHEN (TotalPupils > 0 AND Academies > 0) OR (TotalPupils < 0 AND Academies < 0) THEN Academies / TotalPupils END) AS 'Academies'
     , Avg(CASE WHEN (TotalPupils > 0 AND IncomeFacilitiesServices > 0) OR (TotalPupils < 0 AND IncomeFacilitiesServices < 0) THEN IncomeFacilitiesServices / TotalPupils END) AS 'IncomeFacilitiesServices'
     , Avg(CASE WHEN (TotalPupils > 0 AND IncomeCateringServices > 0) OR (TotalPupils < 0 AND IncomeCateringServices < 0) THEN IncomeCateringServices / TotalPupils END) AS 'IncomeCateringServices'
     , Avg(CASE WHEN (TotalPupils > 0 AND DonationsVoluntaryFunds > 0) OR (TotalPupils < 0 AND DonationsVoluntaryFunds < 0) THEN DonationsVoluntaryFunds / TotalPupils END) AS 'DonationsVoluntaryFunds'
     , Avg(CASE WHEN (TotalPupils > 0 AND ReceiptsSupplyTeacherInsuranceClaims > 0) OR (TotalPupils < 0 AND ReceiptsSupplyTeacherInsuranceClaims < 0) THEN ReceiptsSupplyTeacherInsuranceClaims / TotalPupils END) AS 'ReceiptsSupplyTeacherInsuranceClaims'
     , Avg(CASE WHEN (TotalPupils > 0 AND InvestmentIncome > 0) OR (TotalPupils < 0 AND InvestmentIncome < 0) THEN InvestmentIncome / TotalPupils END) AS 'InvestmentIncome'
     , Avg(CASE WHEN (TotalPupils > 0 AND OtherSelfGeneratedIncome > 0) OR (TotalPupils < 0 AND OtherSelfGeneratedIncome < 0) THEN OtherSelfGeneratedIncome / TotalPupils END) AS 'OtherSelfGeneratedIncome'
FROM Financial
WHERE RunType = 'default'
GROUP BY RunId
       , FinanceType
       , OverallPhase
GO
