DROP VIEW IF EXISTS VW_IncomeTrustDefaultActual
GO

CREATE VIEW VW_IncomeTrustDefaultActual AS
SELECT f.CompanyNumber,
       f.RunId,
       f.TotalIncome,
       f.TotalGrantFunding,
       f.TotalSelfGeneratedFunding,
       f.DirectGrants,
       f.PrePost16Funding,
       f.OtherDfeGrants,
       f.OtherIncomeGrants,
       f.GovernmentSource,
       f.CommunityGrants,
       f.Academies,
       f.IncomeFacilitiesServices,
       f.IncomeCateringServices,
       f.DonationsVoluntaryFunds,
       f.ReceiptsSupplyTeacherInsuranceClaims,
       f.InvestmentIncome,
       f.OtherSelfGeneratedIncome
FROM dbo.TrustFinancial f
WHERE f.RunType = N'default'
GO

DROP VIEW IF EXISTS VW_IncomeTrustDefaultPercentExpenditure
GO

CREATE VIEW VW_IncomeTrustDefaultPercentExpenditure AS
SELECT f.CompanyNumber,
       f.RunId,
       (f.TotalIncome / d.Exp) * 100                          AS 'TotalIncome',
       (f.TotalGrantFunding / d.Exp) * 100                    AS 'TotalGrantFunding',
       (f.TotalSelfGeneratedFunding / d.Exp) * 100            AS 'TotalSelfGeneratedFunding',
       (f.DirectGrants / d.Exp) * 100                         AS 'DirectGrants',
       (f.PrePost16Funding / d.Exp) * 100                     AS 'PrePost16Funding',
       (f.OtherDfeGrants / d.Exp) * 100                       AS 'OtherDfeGrants',
       (f.OtherIncomeGrants / d.Exp) * 100                    AS 'OtherIncomeGrants',
       (f.GovernmentSource / d.Exp) * 100                     AS 'GovernmentSource',
       (f.CommunityGrants / d.Exp) * 100                      AS 'CommunityGrants',
       (f.Academies / d.Exp) * 100                            AS 'Academies',
       (f.IncomeFacilitiesServices / d.Exp) * 100             AS 'IncomeFacilitiesServices',
       (f.IncomeCateringServices / d.Exp) * 100               AS 'IncomeCateringServices',
       (f.DonationsVoluntaryFunds / d.Exp) * 100              AS 'DonationsVoluntaryFunds',
       (f.ReceiptsSupplyTeacherInsuranceClaims / d.Exp) * 100 AS 'ReceiptsSupplyTeacherInsuranceClaims',
       (f.InvestmentIncome / d.Exp) * 100                     AS 'InvestmentIncome',
       (f.OtherSelfGeneratedIncome / d.Exp) * 100             AS 'OtherSelfGeneratedIncome'
FROM dbo.TrustFinancial f
CROSS APPLY (SELECT NULLIF(f.TotalExpenditure, 0.0) AS Exp) d
WHERE f.RunType = N'default'
GO

DROP VIEW IF EXISTS VW_IncomeTrustDefaultPercentIncome
GO

CREATE VIEW VW_IncomeTrustDefaultPercentIncome AS
SELECT f.CompanyNumber,
       f.RunId,
       (f.TotalIncome / d.Inc) * 100                          AS 'TotalIncome',
       (f.TotalGrantFunding / d.Inc) * 100                    AS 'TotalGrantFunding',
       (f.TotalSelfGeneratedFunding / d.Inc) * 100            AS 'TotalSelfGeneratedFunding',
       (f.DirectGrants / d.Inc) * 100                         AS 'DirectGrants',
       (f.PrePost16Funding / d.Inc) * 100                     AS 'PrePost16Funding',
       (f.OtherDfeGrants / d.Inc) * 100                       AS 'OtherDfeGrants',
       (f.OtherIncomeGrants / d.Inc) * 100                    AS 'OtherIncomeGrants',
       (f.GovernmentSource / d.Inc) * 100                     AS 'GovernmentSource',
       (f.CommunityGrants / d.Inc) * 100                      AS 'CommunityGrants',
       (f.Academies / d.Inc) * 100                            AS 'Academies',
       (f.IncomeFacilitiesServices / d.Inc) * 100             AS 'IncomeFacilitiesServices',
       (f.IncomeCateringServices / d.Inc) * 100               AS 'IncomeCateringServices',
       (f.DonationsVoluntaryFunds / d.Inc) * 100              AS 'DonationsVoluntaryFunds',
       (f.ReceiptsSupplyTeacherInsuranceClaims / d.Inc) * 100 AS 'ReceiptsSupplyTeacherInsuranceClaims',
       (f.InvestmentIncome / d.Inc) * 100                     AS 'InvestmentIncome',
       (f.OtherSelfGeneratedIncome / d.Inc) * 100             AS 'OtherSelfGeneratedIncome'
FROM dbo.TrustFinancial f
CROSS APPLY (SELECT NULLIF(f.TotalIncome, 0.0) AS Inc) d
WHERE f.RunType = N'default'
GO

DROP VIEW IF EXISTS VW_IncomeTrustDefaultPerUnit
GO

CREATE VIEW VW_IncomeTrustDefaultPerUnit AS
SELECT f.CompanyNumber,
       f.RunId,
       f.TotalIncome / d.Pupils                          AS 'TotalIncome',
       f.TotalGrantFunding / d.Pupils                    AS 'TotalGrantFunding',
       f.TotalSelfGeneratedFunding / d.Pupils            AS 'TotalSelfGeneratedFunding',
       f.DirectGrants / d.Pupils                         AS 'DirectGrants',
       f.PrePost16Funding / d.Pupils                     AS 'PrePost16Funding',
       f.OtherDfeGrants / d.Pupils                       AS 'OtherDfeGrants',
       f.OtherIncomeGrants / d.Pupils                    AS 'OtherIncomeGrants',
       f.GovernmentSource / d.Pupils                     AS 'GovernmentSource',
       f.CommunityGrants / d.Pupils                      AS 'CommunityGrants',
       f.Academies / d.Pupils                            AS 'Academies',
       f.IncomeFacilitiesServices / d.Pupils             AS 'IncomeFacilitiesServices',
       f.IncomeCateringServices / d.Pupils               AS 'IncomeCateringServices',
       f.DonationsVoluntaryFunds / d.Pupils              AS 'DonationsVoluntaryFunds',
       f.ReceiptsSupplyTeacherInsuranceClaims / d.Pupils AS 'ReceiptsSupplyTeacherInsuranceClaims',
       f.InvestmentIncome / d.Pupils                     AS 'InvestmentIncome',
       f.OtherSelfGeneratedIncome / d.Pupils             AS 'OtherSelfGeneratedIncome'
FROM dbo.TrustFinancial f
CROSS APPLY (SELECT NULLIF(f.TotalPupils, 0.0) AS Pupils) d
WHERE f.RunType = N'default'
GO
