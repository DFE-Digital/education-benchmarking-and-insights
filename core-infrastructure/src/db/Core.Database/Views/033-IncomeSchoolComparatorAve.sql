DROP VIEW IF EXISTS VW_IncomeSchoolDefaultComparatorAveActual
GO

CREATE VIEW VW_IncomeSchoolDefaultComparatorAveActual AS
SELECT cs.URN
     , cs.RunId
     , Avg(CASE WHEN c.TotalIncome > 0 THEN c.TotalIncome END) AS 'TotalIncome'
     , Avg(CASE WHEN c.TotalGrantFunding > 0 THEN c.TotalGrantFunding END) AS 'TotalGrantFunding'
     , Avg(CASE WHEN c.TotalSelfGeneratedFunding > 0 THEN c.TotalSelfGeneratedFunding END) AS 'TotalSelfGeneratedFunding'
     , Avg(CASE WHEN c.DirectRevenueFinancing > 0 THEN c.DirectRevenueFinancing END) AS 'DirectRevenueFinancing'
     , Avg(CASE WHEN c.DirectGrants > 0 THEN c.DirectGrants END) AS 'DirectGrants'
     , Avg(CASE WHEN c.PrePost16Funding > 0 THEN c.PrePost16Funding END) AS 'PrePost16Funding'
     , Avg(CASE WHEN c.OtherDfeGrants > 0 THEN c.OtherDfeGrants END) AS 'OtherDfeGrants'
     , Avg(CASE WHEN c.OtherIncomeGrants > 0 THEN c.OtherIncomeGrants END) AS 'OtherIncomeGrants'
     , Avg(CASE WHEN c.GovernmentSource > 0 THEN c.GovernmentSource END) AS 'GovernmentSource'
     , Avg(CASE WHEN c.CommunityGrants > 0 THEN c.CommunityGrants END) AS 'CommunityGrants'
     , Avg(CASE WHEN c.Academies > 0 THEN c.Academies END) AS 'Academies'
     , Avg(CASE WHEN c.IncomeFacilitiesServices > 0 THEN c.IncomeFacilitiesServices END) AS 'IncomeFacilitiesServices'
     , Avg(CASE WHEN c.IncomeCateringServices > 0 THEN c.IncomeCateringServices END) AS 'IncomeCateringServices'
     , Avg(CASE WHEN c.DonationsVoluntaryFunds > 0 THEN c.DonationsVoluntaryFunds END) AS 'DonationsVoluntaryFunds'
     , Avg(CASE WHEN c.ReceiptsSupplyTeacherInsuranceClaims > 0 THEN c.ReceiptsSupplyTeacherInsuranceClaims END) AS 'ReceiptsSupplyTeacherInsuranceClaims'
     , Avg(CASE WHEN c.InvestmentIncome > 0 THEN c.InvestmentIncome END) AS 'InvestmentIncome'
     , Avg(CASE WHEN c.OtherSelfGeneratedIncome > 0 THEN c.OtherSelfGeneratedIncome END) AS 'OtherSelfGeneratedIncome'
FROM ComparatorSet cs
         CROSS APPLY OPENJSON(cs.Pupil) WITH (ComparatorURN nvarchar(6) '$') j
         INNER JOIN Financial c
                    ON c.RunType = 'default'
                        AND c.RunId = cs.RunId
                        AND c.URN = j.ComparatorURN
WHERE cs.RunType = 'default'
GROUP BY cs.URN
       , cs.RunId
GO

DROP VIEW IF EXISTS VW_IncomeSchoolDefaultComparatorAvePercentExpenditure
GO

CREATE VIEW VW_IncomeSchoolDefaultComparatorAvePercentExpenditure AS
SELECT cs.URN
     , cs.RunId
     , Avg(CASE WHEN (c.TotalExpenditure > 0 AND c.TotalIncome > 0) OR (c.TotalExpenditure < 0 AND c.TotalIncome < 0) THEN (c.TotalIncome / c.TotalExpenditure) * 100 END) AS 'TotalIncome'
     , Avg(CASE WHEN (c.TotalExpenditure > 0 AND c.TotalGrantFunding > 0) OR (c.TotalExpenditure < 0 AND c.TotalGrantFunding < 0) THEN (c.TotalGrantFunding / c.TotalExpenditure) * 100 END) AS 'TotalGrantFunding'
     , Avg(CASE WHEN (c.TotalExpenditure > 0 AND c.TotalSelfGeneratedFunding > 0) OR (c.TotalExpenditure < 0 AND c.TotalSelfGeneratedFunding < 0) THEN (c.TotalSelfGeneratedFunding / c.TotalExpenditure) * 100 END) AS 'TotalSelfGeneratedFunding'
     , Avg(CASE WHEN (c.TotalExpenditure > 0 AND c.DirectRevenueFinancing > 0) OR (c.TotalExpenditure < 0 AND c.DirectRevenueFinancing < 0) THEN (c.DirectRevenueFinancing / c.TotalExpenditure) * 100 END) AS 'DirectRevenueFinancing'
     , Avg(CASE WHEN (c.TotalExpenditure > 0 AND c.DirectGrants > 0) OR (c.TotalExpenditure < 0 AND c.DirectGrants < 0) THEN (c.DirectGrants / c.TotalExpenditure) * 100 END) AS 'DirectGrants'
     , Avg(CASE WHEN (c.TotalExpenditure > 0 AND c.PrePost16Funding > 0) OR (c.TotalExpenditure < 0 AND c.PrePost16Funding < 0) THEN (c.PrePost16Funding / c.TotalExpenditure) * 100 END) AS 'PrePost16Funding'
     , Avg(CASE WHEN (c.TotalExpenditure > 0 AND c.OtherDfeGrants > 0) OR (c.TotalExpenditure < 0 AND c.OtherDfeGrants < 0) THEN (c.OtherDfeGrants / c.TotalExpenditure) * 100 END) AS 'OtherDfeGrants'
     , Avg(CASE WHEN (c.TotalExpenditure > 0 AND c.OtherIncomeGrants > 0) OR (c.TotalExpenditure < 0 AND c.OtherIncomeGrants < 0) THEN (c.OtherIncomeGrants / c.TotalExpenditure) * 100 END) AS 'OtherIncomeGrants'
     , Avg(CASE WHEN (c.TotalExpenditure > 0 AND c.GovernmentSource > 0) OR (c.TotalExpenditure < 0 AND c.GovernmentSource < 0) THEN (c.GovernmentSource / c.TotalExpenditure) * 100 END) AS 'GovernmentSource'
     , Avg(CASE WHEN (c.TotalExpenditure > 0 AND c.CommunityGrants > 0) OR (c.TotalExpenditure < 0 AND c.CommunityGrants < 0) THEN (c.CommunityGrants / c.TotalExpenditure) * 100 END) AS 'CommunityGrants'
     , Avg(CASE WHEN (c.TotalExpenditure > 0 AND c.Academies > 0) OR (c.TotalExpenditure < 0 AND c.Academies < 0) THEN (c.Academies / c.TotalExpenditure) * 100 END) AS 'Academies'
     , Avg(CASE WHEN (c.TotalExpenditure > 0 AND c.IncomeFacilitiesServices > 0) OR (c.TotalExpenditure < 0 AND c.IncomeFacilitiesServices < 0) THEN (c.IncomeFacilitiesServices / c.TotalExpenditure) * 100 END) AS 'IncomeFacilitiesServices'
     , Avg(CASE WHEN (c.TotalExpenditure > 0 AND c.IncomeCateringServices > 0) OR (c.TotalExpenditure < 0 AND c.IncomeCateringServices < 0) THEN (c.IncomeCateringServices / c.TotalExpenditure) * 100 END) AS 'IncomeCateringServices'
     , Avg(CASE WHEN (c.TotalExpenditure > 0 AND c.DonationsVoluntaryFunds > 0) OR (c.TotalExpenditure < 0 AND c.DonationsVoluntaryFunds < 0) THEN (c.DonationsVoluntaryFunds / c.TotalExpenditure) * 100 END) AS 'DonationsVoluntaryFunds'
     , Avg(CASE WHEN (c.TotalExpenditure > 0 AND c.ReceiptsSupplyTeacherInsuranceClaims > 0) OR (c.TotalExpenditure < 0 AND c.ReceiptsSupplyTeacherInsuranceClaims < 0) THEN (c.ReceiptsSupplyTeacherInsuranceClaims / c.TotalExpenditure) * 100 END) AS 'ReceiptsSupplyTeacherInsuranceClaims'
     , Avg(CASE WHEN (c.TotalExpenditure > 0 AND c.InvestmentIncome > 0) OR (c.TotalExpenditure < 0 AND c.InvestmentIncome < 0) THEN (c.InvestmentIncome / c.TotalExpenditure) * 100 END) AS 'InvestmentIncome'
     , Avg(CASE WHEN (c.TotalExpenditure > 0 AND c.OtherSelfGeneratedIncome > 0) OR (c.TotalExpenditure < 0 AND c.OtherSelfGeneratedIncome < 0) THEN (c.OtherSelfGeneratedIncome / c.TotalExpenditure) * 100 END) AS 'OtherSelfGeneratedIncome'
FROM ComparatorSet cs
         CROSS APPLY OPENJSON(cs.Pupil) WITH (ComparatorURN nvarchar(6) '$') j
         INNER JOIN Financial c
                    ON c.RunType = 'default'
                        AND c.RunId = cs.RunId
                        AND c.URN = j.ComparatorURN
WHERE cs.RunType = 'default'
GROUP BY cs.URN
       , cs.RunId
GO

DROP VIEW IF EXISTS VW_IncomeSchoolDefaultComparatorAvePercentIncome
GO

CREATE VIEW VW_IncomeSchoolDefaultComparatorAvePercentIncome AS
SELECT cs.URN
     , cs.RunId
     , Avg(CASE WHEN c.TotalIncome != 0 THEN (c.TotalIncome / c.TotalIncome) * 100 END) AS 'TotalIncome'
     , Avg(CASE WHEN (c.TotalIncome > 0 AND c.TotalGrantFunding > 0) OR (c.TotalIncome < 0 AND c.TotalGrantFunding < 0) THEN (c.TotalGrantFunding / c.TotalIncome) * 100 END) AS 'TotalGrantFunding'
     , Avg(CASE WHEN (c.TotalIncome > 0 AND c.TotalSelfGeneratedFunding > 0) OR (c.TotalIncome < 0 AND c.TotalSelfGeneratedFunding < 0) THEN (c.TotalSelfGeneratedFunding / c.TotalIncome) * 100 END) AS 'TotalSelfGeneratedFunding'
     , Avg(CASE WHEN (c.TotalIncome > 0 AND c.DirectRevenueFinancing > 0) OR (c.TotalIncome < 0 AND c.DirectRevenueFinancing < 0) THEN (c.DirectRevenueFinancing / c.TotalIncome) * 100 END) AS 'DirectRevenueFinancing'
     , Avg(CASE WHEN (c.TotalIncome > 0 AND c.DirectGrants > 0) OR (c.TotalIncome < 0 AND c.DirectGrants < 0) THEN (c.DirectGrants / c.TotalIncome) * 100 END) AS 'DirectGrants'
     , Avg(CASE WHEN (c.TotalIncome > 0 AND c.PrePost16Funding > 0) OR (c.TotalIncome < 0 AND c.PrePost16Funding < 0) THEN (c.PrePost16Funding / c.TotalIncome) * 100 END) AS 'PrePost16Funding'
     , Avg(CASE WHEN (c.TotalIncome > 0 AND c.OtherDfeGrants > 0) OR (c.TotalIncome < 0 AND c.OtherDfeGrants < 0) THEN (c.OtherDfeGrants / c.TotalIncome) * 100 END) AS 'OtherDfeGrants'
     , Avg(CASE WHEN (c.TotalIncome > 0 AND c.OtherIncomeGrants > 0) OR (c.TotalIncome < 0 AND c.OtherIncomeGrants < 0) THEN (c.OtherIncomeGrants / c.TotalIncome) * 100 END) AS 'OtherIncomeGrants'
     , Avg(CASE WHEN (c.TotalIncome > 0 AND c.GovernmentSource > 0) OR (c.TotalIncome < 0 AND c.GovernmentSource < 0) THEN (c.GovernmentSource / c.TotalIncome) * 100 END) AS 'GovernmentSource'
     , Avg(CASE WHEN (c.TotalIncome > 0 AND c.CommunityGrants > 0) OR (c.TotalIncome < 0 AND c.CommunityGrants < 0) THEN (c.CommunityGrants / c.TotalIncome) * 100 END) AS 'CommunityGrants'
     , Avg(CASE WHEN (c.TotalIncome > 0 AND c.Academies > 0) OR (c.TotalIncome < 0 AND c.Academies < 0) THEN (c.Academies / c.TotalIncome) * 100 END) AS 'Academies'
     , Avg(CASE WHEN (c.TotalIncome > 0 AND c.IncomeFacilitiesServices > 0) OR (c.TotalIncome < 0 AND c.IncomeFacilitiesServices < 0) THEN (c.IncomeFacilitiesServices / c.TotalIncome) * 100 END) AS 'IncomeFacilitiesServices'
     , Avg(CASE WHEN (c.TotalIncome > 0 AND c.IncomeCateringServices > 0) OR (c.TotalIncome < 0 AND c.IncomeCateringServices < 0) THEN (c.IncomeCateringServices / c.TotalIncome) * 100 END) AS 'IncomeCateringServices'
     , Avg(CASE WHEN (c.TotalIncome > 0 AND c.DonationsVoluntaryFunds > 0) OR (c.TotalIncome < 0 AND c.DonationsVoluntaryFunds < 0) THEN (c.DonationsVoluntaryFunds / c.TotalIncome) * 100 END) AS 'DonationsVoluntaryFunds'
     , Avg(CASE WHEN (c.TotalIncome > 0 AND c.ReceiptsSupplyTeacherInsuranceClaims > 0) OR (c.TotalIncome < 0 AND c.ReceiptsSupplyTeacherInsuranceClaims < 0) THEN (c.ReceiptsSupplyTeacherInsuranceClaims / c.TotalIncome) * 100 END) AS 'ReceiptsSupplyTeacherInsuranceClaims'
     , Avg(CASE WHEN (c.TotalIncome > 0 AND c.InvestmentIncome > 0) OR (c.TotalIncome < 0 AND c.InvestmentIncome < 0) THEN (c.InvestmentIncome / c.TotalIncome) * 100 END) AS 'InvestmentIncome'
     , Avg(CASE WHEN (c.TotalIncome > 0 AND c.OtherSelfGeneratedIncome > 0) OR (c.TotalIncome < 0 AND c.OtherSelfGeneratedIncome < 0) THEN (c.OtherSelfGeneratedIncome / c.TotalIncome) * 100 END) AS 'OtherSelfGeneratedIncome'
FROM ComparatorSet cs
         CROSS APPLY OPENJSON(cs.Pupil) WITH (ComparatorURN nvarchar(6) '$') j
         INNER JOIN Financial c
                    ON c.RunType = 'default'
                        AND c.RunId = cs.RunId
                        AND c.URN = j.ComparatorURN
WHERE cs.RunType = 'default'
GROUP BY cs.URN
       , cs.RunId
GO

DROP VIEW IF EXISTS VW_IncomeSchoolDefaultComparatorAvePerUnit
GO

CREATE VIEW VW_IncomeSchoolDefaultComparatorAvePerUnit AS
SELECT cs.URN
     , cs.RunId
     , Avg(CASE WHEN (c.TotalPupils > 0 AND c.TotalIncome > 0) OR (c.TotalPupils < 0 AND c.TotalIncome < 0) THEN c.TotalIncome / c.TotalPupils END) AS 'TotalIncome'
     , Avg(CASE WHEN (c.TotalPupils > 0 AND c.TotalGrantFunding > 0) OR (c.TotalPupils < 0 AND c.TotalGrantFunding < 0) THEN c.TotalGrantFunding / c.TotalPupils END) AS 'TotalGrantFunding'
     , Avg(CASE WHEN (c.TotalPupils > 0 AND c.TotalSelfGeneratedFunding > 0) OR (c.TotalPupils < 0 AND c.TotalSelfGeneratedFunding < 0) THEN c.TotalSelfGeneratedFunding / c.TotalPupils END) AS 'TotalSelfGeneratedFunding'
     , Avg(CASE WHEN (c.TotalPupils > 0 AND c.DirectRevenueFinancing > 0) OR (c.TotalPupils < 0 AND c.DirectRevenueFinancing < 0) THEN c.DirectRevenueFinancing / c.TotalPupils END) AS 'DirectRevenueFinancing'
     , Avg(CASE WHEN (c.TotalPupils > 0 AND c.DirectGrants > 0) OR (c.TotalPupils < 0 AND c.DirectGrants < 0) THEN c.DirectGrants / c.TotalPupils END) AS 'DirectGrants'
     , Avg(CASE WHEN (c.TotalPupils > 0 AND c.PrePost16Funding > 0) OR (c.TotalPupils < 0 AND c.PrePost16Funding < 0) THEN c.PrePost16Funding / c.TotalPupils END) AS 'PrePost16Funding'
     , Avg(CASE WHEN (c.TotalPupils > 0 AND c.OtherDfeGrants > 0) OR (c.TotalPupils < 0 AND c.OtherDfeGrants < 0) THEN c.OtherDfeGrants / c.TotalPupils END) AS 'OtherDfeGrants'
     , Avg(CASE WHEN (c.TotalPupils > 0 AND c.OtherIncomeGrants > 0) OR (c.TotalPupils < 0 AND c.OtherIncomeGrants < 0) THEN c.OtherIncomeGrants / c.TotalPupils END) AS 'OtherIncomeGrants'
     , Avg(CASE WHEN (c.TotalPupils > 0 AND c.GovernmentSource > 0) OR (c.TotalPupils < 0 AND c.GovernmentSource < 0) THEN c.GovernmentSource / c.TotalPupils END) AS 'GovernmentSource'
     , Avg(CASE WHEN (c.TotalPupils > 0 AND c.CommunityGrants > 0) OR (c.TotalPupils < 0 AND c.CommunityGrants < 0) THEN c.CommunityGrants / c.TotalPupils END) AS 'CommunityGrants'
     , Avg(CASE WHEN (c.TotalPupils > 0 AND c.Academies > 0) OR (c.TotalPupils < 0 AND c.Academies < 0) THEN c.Academies / c.TotalPupils END) AS 'Academies'
     , Avg(CASE WHEN (c.TotalPupils > 0 AND c.IncomeFacilitiesServices > 0) OR (c.TotalPupils < 0 AND c.IncomeFacilitiesServices < 0) THEN c.IncomeFacilitiesServices / c.TotalPupils END) AS 'IncomeFacilitiesServices'
     , Avg(CASE WHEN (c.TotalPupils > 0 AND c.IncomeCateringServices > 0) OR (c.TotalPupils < 0 AND c.IncomeCateringServices < 0) THEN c.IncomeCateringServices / c.TotalPupils END) AS 'IncomeCateringServices'
     , Avg(CASE WHEN (c.TotalPupils > 0 AND c.DonationsVoluntaryFunds > 0) OR (c.TotalPupils < 0 AND c.DonationsVoluntaryFunds < 0) THEN c.DonationsVoluntaryFunds / c.TotalPupils END) AS 'DonationsVoluntaryFunds'
     , Avg(CASE WHEN (c.TotalPupils > 0 AND c.ReceiptsSupplyTeacherInsuranceClaims > 0) OR (c.TotalPupils < 0 AND c.ReceiptsSupplyTeacherInsuranceClaims < 0) THEN c.ReceiptsSupplyTeacherInsuranceClaims / c.TotalPupils END) AS 'ReceiptsSupplyTeacherInsuranceClaims'
     , Avg(CASE WHEN (c.TotalPupils > 0 AND c.InvestmentIncome > 0) OR (c.TotalPupils < 0 AND c.InvestmentIncome < 0) THEN c.InvestmentIncome / c.TotalPupils END) AS 'InvestmentIncome'
     , Avg(CASE WHEN (c.TotalPupils > 0 AND c.OtherSelfGeneratedIncome > 0) OR (c.TotalPupils < 0 AND c.OtherSelfGeneratedIncome < 0) THEN c.OtherSelfGeneratedIncome / c.TotalPupils END) AS 'OtherSelfGeneratedIncome'
FROM ComparatorSet cs
         CROSS APPLY OPENJSON(cs.Pupil) WITH (ComparatorURN nvarchar(6) '$') j
         INNER JOIN Financial c
                    ON c.RunType = 'default'
                        AND c.RunId = cs.RunId
                        AND c.URN = j.ComparatorURN
WHERE cs.RunType = 'default'
GROUP BY cs.URN
       , cs.RunId
GO
