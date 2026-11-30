DROP VIEW IF EXISTS VW_ExpenditureSchoolDefaultComparatorAvgActual
GO

CREATE VIEW VW_ExpenditureSchoolDefaultComparatorAvgActual AS
SELECT cs.URN
     , cs.RunId
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TotalExpenditure > 0.0 THEN f.TotalExpenditure END) AS TotalExpenditure
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TotalTeachingSupportStaffCosts > 0.0 THEN f.TotalTeachingSupportStaffCosts END) AS TotalTeachingSupportStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TeachingStaffCosts > 0.0 THEN f.TeachingStaffCosts END) AS TeachingStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.SupplyTeachingStaffCosts > 0.0 THEN f.SupplyTeachingStaffCosts END) AS SupplyTeachingStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.EducationalConsultancyCosts > 0.0 THEN f.EducationalConsultancyCosts END) AS EducationalConsultancyCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.EducationSupportStaffCosts > 0.0 THEN f.EducationSupportStaffCosts END) AS EducationSupportStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.AgencySupplyTeachingStaffCosts > 0.0 THEN f.AgencySupplyTeachingStaffCosts END) AS AgencySupplyTeachingStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TotalNonEducationalSupportStaffCosts > 0.0 THEN f.TotalNonEducationalSupportStaffCosts END) AS TotalNonEducationalSupportStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.AdministrativeClericalStaffCosts > 0.0 THEN f.AdministrativeClericalStaffCosts END) AS AdministrativeClericalStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.AuditorsCosts > 0.0 THEN f.AuditorsCosts END) AS AuditorsCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.OtherStaffCosts > 0.0 THEN f.OtherStaffCosts END) AS OtherStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.ProfessionalServicesNonCurriculumCosts > 0.0 THEN f.ProfessionalServicesNonCurriculumCosts END) AS ProfessionalServicesNonCurriculumCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TotalEducationalSuppliesCosts > 0.0 THEN f.TotalEducationalSuppliesCosts END) AS TotalEducationalSuppliesCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.ExaminationFeesCosts > 0.0 THEN f.ExaminationFeesCosts END) AS ExaminationFeesCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.LearningResourcesNonIctCosts > 0.0 THEN f.LearningResourcesNonIctCosts END) AS LearningResourcesNonIctCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.LearningResourcesIctCosts > 0.0 THEN f.LearningResourcesIctCosts END) AS LearningResourcesIctCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TotalGrossCateringCosts > 0.0 THEN f.TotalGrossCateringCosts END) AS TotalGrossCateringCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TotalNetCateringCostsCosts > 0.0 THEN f.TotalNetCateringCostsCosts END) AS TotalNetCateringCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.CateringStaffCosts > 0.0 THEN f.CateringStaffCosts END) AS CateringStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.CateringSuppliesCosts > 0.0 THEN f.CateringSuppliesCosts END) AS CateringSuppliesCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TotalOtherCosts > 0.0 THEN f.TotalOtherCosts END) AS TotalOtherCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.GroundsMaintenanceCosts > 0.0 THEN f.GroundsMaintenanceCosts END) AS GroundsMaintenanceCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.IndirectEmployeeExpenses > 0.0 THEN f.IndirectEmployeeExpenses END) AS IndirectEmployeeExpenses
     , Avg(CASE WHEN j.IsPupil = 1 AND f.InterestChargesLoanBank > 0.0 THEN f.InterestChargesLoanBank END) AS InterestChargesLoanBank
     , Avg(CASE WHEN j.IsPupil = 1 AND f.OtherInsurancePremiumsCosts > 0.0 THEN f.OtherInsurancePremiumsCosts END) AS OtherInsurancePremiumsCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.PrivateFinanceInitiativeCharges > 0.0 THEN f.PrivateFinanceInitiativeCharges END) AS PrivateFinanceInitiativeCharges
     , Avg(CASE WHEN j.IsPupil = 1 AND f.RentRatesCosts > 0.0 THEN f.RentRatesCosts END) AS RentRatesCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.SpecialFacilitiesCosts > 0.0 THEN f.SpecialFacilitiesCosts END) AS SpecialFacilitiesCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.StaffDevelopmentTrainingCosts > 0.0 THEN f.StaffDevelopmentTrainingCosts END) AS StaffDevelopmentTrainingCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.StaffRelatedInsuranceCosts > 0.0 THEN f.StaffRelatedInsuranceCosts END) AS StaffRelatedInsuranceCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.SupplyTeacherInsurableCosts > 0.0 THEN f.SupplyTeacherInsurableCosts END) AS SupplyTeacherInsurableCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.CommunityFocusedSchoolStaff > 0.0 THEN f.CommunityFocusedSchoolStaff END) AS CommunityFocusedSchoolStaff
     , Avg(CASE WHEN j.IsPupil = 1 AND f.CommunityFocusedSchoolCosts > 0.0 THEN f.CommunityFocusedSchoolCosts END) AS CommunityFocusedSchoolCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.AdministrativeSuppliesNonEducationalCosts > 0.0 THEN f.AdministrativeSuppliesNonEducationalCosts END) AS AdministrativeSuppliesNonEducationalCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.TotalPremisesStaffServiceCosts > 0.0 THEN f.TotalPremisesStaffServiceCosts END) AS TotalPremisesStaffServiceCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.CleaningCaretakingCosts > 0.0 THEN f.CleaningCaretakingCosts END) AS CleaningCaretakingCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.MaintenancePremisesCosts > 0.0 THEN f.MaintenancePremisesCosts END) AS MaintenancePremisesCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.OtherOccupationCosts > 0.0 THEN f.OtherOccupationCosts END) AS OtherOccupationCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.PremisesStaffCosts > 0.0 THEN f.PremisesStaffCosts END) AS PremisesStaffCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.TotalUtilitiesCosts > 0.0 THEN f.TotalUtilitiesCosts END) AS TotalUtilitiesCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.EnergyCosts > 0.0 THEN f.EnergyCosts END) AS EnergyCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.WaterSewerageCosts > 0.0 THEN f.WaterSewerageCosts END) AS WaterSewerageCosts
FROM ComparatorSet cs
         CROSS APPLY (
             SELECT ComparatorURN, 1 AS IsPupil, 0 AS IsBuilding
             FROM OPENJSON(cs.Pupil) WITH (ComparatorURN nvarchar(6) '$')
             UNION ALL
             SELECT ComparatorURN, 0 AS IsPupil, 1 AS IsBuilding
             FROM OPENJSON(cs.Building) WITH (ComparatorURN nvarchar(6) '$')
         ) j
         INNER JOIN Financial f
                    ON f.RunType = 'default'
                        AND f.RunId = cs.RunId
                        AND f.URN = j.ComparatorURN
WHERE cs.RunType = 'default'
GROUP BY cs.URN
       , cs.RunId
GO

DROP VIEW IF EXISTS VW_ExpenditureSchoolDefaultComparatorAvgPercentExpenditure
GO

CREATE VIEW VW_ExpenditureSchoolDefaultComparatorAvgPercentExpenditure AS
SELECT cs.URN
     , cs.RunId
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TotalExpenditure > 0.0 THEN (f.TotalExpenditure / f.TotalExpenditure) * 100 END) AS TotalExpenditure
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TotalTeachingSupportStaffCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.TotalTeachingSupportStaffCosts / f.TotalExpenditure) * 100 END) AS TotalTeachingSupportStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TeachingStaffCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.TeachingStaffCosts / f.TotalExpenditure) * 100 END) AS TeachingStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.SupplyTeachingStaffCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.SupplyTeachingStaffCosts / f.TotalExpenditure) * 100 END) AS SupplyTeachingStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.EducationalConsultancyCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.EducationalConsultancyCosts / f.TotalExpenditure) * 100 END) AS EducationalConsultancyCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.EducationSupportStaffCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.EducationSupportStaffCosts / f.TotalExpenditure) * 100 END) AS EducationSupportStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.AgencySupplyTeachingStaffCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.AgencySupplyTeachingStaffCosts / f.TotalExpenditure) * 100 END) AS AgencySupplyTeachingStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TotalNonEducationalSupportStaffCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.TotalNonEducationalSupportStaffCosts / f.TotalExpenditure) * 100 END) AS TotalNonEducationalSupportStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.AdministrativeClericalStaffCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.AdministrativeClericalStaffCosts / f.TotalExpenditure) * 100 END) AS AdministrativeClericalStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.AuditorsCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.AuditorsCosts / f.TotalExpenditure) * 100 END) AS AuditorsCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.OtherStaffCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.OtherStaffCosts / f.TotalExpenditure) * 100 END) AS OtherStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.ProfessionalServicesNonCurriculumCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.ProfessionalServicesNonCurriculumCosts / f.TotalExpenditure) * 100 END) AS ProfessionalServicesNonCurriculumCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TotalEducationalSuppliesCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.TotalEducationalSuppliesCosts / f.TotalExpenditure) * 100 END) AS TotalEducationalSuppliesCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.ExaminationFeesCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.ExaminationFeesCosts / f.TotalExpenditure) * 100 END) AS ExaminationFeesCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.LearningResourcesNonIctCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.LearningResourcesNonIctCosts / f.TotalExpenditure) * 100 END) AS LearningResourcesNonIctCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.LearningResourcesIctCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.LearningResourcesIctCosts / f.TotalExpenditure) * 100 END) AS LearningResourcesIctCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TotalGrossCateringCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.TotalGrossCateringCosts / f.TotalExpenditure) * 100 END) AS TotalGrossCateringCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TotalNetCateringCostsCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.TotalNetCateringCostsCosts / f.TotalExpenditure) * 100 END) AS TotalNetCateringCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.CateringStaffCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.CateringStaffCosts / f.TotalExpenditure) * 100 END) AS CateringStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.CateringSuppliesCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.CateringSuppliesCosts / f.TotalExpenditure) * 100 END) AS CateringSuppliesCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TotalOtherCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.TotalOtherCosts / f.TotalExpenditure) * 100 END) AS TotalOtherCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.GroundsMaintenanceCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.GroundsMaintenanceCosts / f.TotalExpenditure) * 100 END) AS GroundsMaintenanceCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.IndirectEmployeeExpenses > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.IndirectEmployeeExpenses / f.TotalExpenditure) * 100 END) AS IndirectEmployeeExpenses
     , Avg(CASE WHEN j.IsPupil = 1 AND f.InterestChargesLoanBank > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.InterestChargesLoanBank / f.TotalExpenditure) * 100 END) AS InterestChargesLoanBank
     , Avg(CASE WHEN j.IsPupil = 1 AND f.OtherInsurancePremiumsCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.OtherInsurancePremiumsCosts / f.TotalExpenditure) * 100 END) AS OtherInsurancePremiumsCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.PrivateFinanceInitiativeCharges > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.PrivateFinanceInitiativeCharges / f.TotalExpenditure) * 100 END) AS PrivateFinanceInitiativeCharges
     , Avg(CASE WHEN j.IsPupil = 1 AND f.RentRatesCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.RentRatesCosts / f.TotalExpenditure) * 100 END) AS RentRatesCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.SpecialFacilitiesCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.SpecialFacilitiesCosts / f.TotalExpenditure) * 100 END) AS SpecialFacilitiesCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.StaffDevelopmentTrainingCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.StaffDevelopmentTrainingCosts / f.TotalExpenditure) * 100 END) AS StaffDevelopmentTrainingCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.StaffRelatedInsuranceCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.StaffRelatedInsuranceCosts / f.TotalExpenditure) * 100 END) AS StaffRelatedInsuranceCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.SupplyTeacherInsurableCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.SupplyTeacherInsurableCosts / f.TotalExpenditure) * 100 END) AS SupplyTeacherInsurableCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.CommunityFocusedSchoolStaff > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.CommunityFocusedSchoolStaff / f.TotalExpenditure) * 100 END) AS CommunityFocusedSchoolStaff
     , Avg(CASE WHEN j.IsPupil = 1 AND f.CommunityFocusedSchoolCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.CommunityFocusedSchoolCosts / f.TotalExpenditure) * 100 END) AS CommunityFocusedSchoolCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.AdministrativeSuppliesNonEducationalCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.AdministrativeSuppliesNonEducationalCosts / f.TotalExpenditure) * 100 END) AS AdministrativeSuppliesNonEducationalCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.TotalPremisesStaffServiceCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.TotalPremisesStaffServiceCosts / f.TotalExpenditure) * 100 END) AS TotalPremisesStaffServiceCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.CleaningCaretakingCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.CleaningCaretakingCosts / f.TotalExpenditure) * 100 END) AS CleaningCaretakingCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.MaintenancePremisesCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.MaintenancePremisesCosts / f.TotalExpenditure) * 100 END) AS MaintenancePremisesCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.OtherOccupationCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.OtherOccupationCosts / f.TotalExpenditure) * 100 END) AS OtherOccupationCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.PremisesStaffCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.PremisesStaffCosts / f.TotalExpenditure) * 100 END) AS PremisesStaffCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.TotalUtilitiesCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.TotalUtilitiesCosts / f.TotalExpenditure) * 100 END) AS TotalUtilitiesCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.EnergyCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.EnergyCosts / f.TotalExpenditure) * 100 END) AS EnergyCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.WaterSewerageCosts > 0.0 AND f.TotalExpenditure > 0.0 THEN (f.WaterSewerageCosts / f.TotalExpenditure) * 100 END) AS WaterSewerageCosts
FROM ComparatorSet cs
         CROSS APPLY (
             SELECT ComparatorURN, 1 AS IsPupil, 0 AS IsBuilding
             FROM OPENJSON(cs.Pupil) WITH (ComparatorURN nvarchar(6) '$')
             UNION ALL
             SELECT ComparatorURN, 0 AS IsPupil, 1 AS IsBuilding
             FROM OPENJSON(cs.Building) WITH (ComparatorURN nvarchar(6) '$')
         ) j
         INNER JOIN Financial f
                    ON f.RunType = 'default'
                        AND f.RunId = cs.RunId
                        AND f.URN = j.ComparatorURN
WHERE cs.RunType = 'default'
GROUP BY cs.URN
       , cs.RunId
GO

DROP VIEW IF EXISTS VW_ExpenditureSchoolDefaultComparatorAvgPercentIncome
GO

CREATE VIEW VW_ExpenditureSchoolDefaultComparatorAvgPercentIncome AS
SELECT cs.URN
     , cs.RunId
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TotalExpenditure > 0.0 AND f.TotalIncome > 0.0 THEN (f.TotalExpenditure / f.TotalIncome) * 100 END) AS TotalExpenditure
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TotalTeachingSupportStaffCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.TotalTeachingSupportStaffCosts / f.TotalIncome) * 100 END) AS TotalTeachingSupportStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TeachingStaffCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.TeachingStaffCosts / f.TotalIncome) * 100 END) AS TeachingStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.SupplyTeachingStaffCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.SupplyTeachingStaffCosts / f.TotalIncome) * 100 END) AS SupplyTeachingStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.EducationalConsultancyCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.EducationalConsultancyCosts / f.TotalIncome) * 100 END) AS EducationalConsultancyCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.EducationSupportStaffCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.EducationSupportStaffCosts / f.TotalIncome) * 100 END) AS EducationSupportStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.AgencySupplyTeachingStaffCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.AgencySupplyTeachingStaffCosts / f.TotalIncome) * 100 END) AS AgencySupplyTeachingStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TotalNonEducationalSupportStaffCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.TotalNonEducationalSupportStaffCosts / f.TotalIncome) * 100 END) AS TotalNonEducationalSupportStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.AdministrativeClericalStaffCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.AdministrativeClericalStaffCosts / f.TotalIncome) * 100 END) AS AdministrativeClericalStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.AuditorsCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.AuditorsCosts / f.TotalIncome) * 100 END) AS AuditorsCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.OtherStaffCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.OtherStaffCosts / f.TotalIncome) * 100 END) AS OtherStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.ProfessionalServicesNonCurriculumCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.ProfessionalServicesNonCurriculumCosts / f.TotalIncome) * 100 END) AS ProfessionalServicesNonCurriculumCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TotalEducationalSuppliesCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.TotalEducationalSuppliesCosts / f.TotalIncome) * 100 END) AS TotalEducationalSuppliesCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.ExaminationFeesCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.ExaminationFeesCosts / f.TotalIncome) * 100 END) AS ExaminationFeesCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.LearningResourcesNonIctCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.LearningResourcesNonIctCosts / f.TotalIncome) * 100 END) AS LearningResourcesNonIctCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.LearningResourcesIctCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.LearningResourcesIctCosts / f.TotalIncome) * 100 END) AS LearningResourcesIctCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TotalGrossCateringCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.TotalGrossCateringCosts / f.TotalIncome) * 100 END) AS TotalGrossCateringCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TotalNetCateringCostsCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.TotalNetCateringCostsCosts / f.TotalIncome) * 100 END) AS TotalNetCateringCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.CateringStaffCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.CateringStaffCosts / f.TotalIncome) * 100 END) AS CateringStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.CateringSuppliesCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.CateringSuppliesCosts / f.TotalIncome) * 100 END) AS CateringSuppliesCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TotalOtherCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.TotalOtherCosts / f.TotalIncome) * 100 END) AS TotalOtherCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.GroundsMaintenanceCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.GroundsMaintenanceCosts / f.TotalIncome) * 100 END) AS GroundsMaintenanceCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.IndirectEmployeeExpenses > 0.0 AND f.TotalIncome > 0.0 THEN (f.IndirectEmployeeExpenses / f.TotalIncome) * 100 END) AS IndirectEmployeeExpenses
     , Avg(CASE WHEN j.IsPupil = 1 AND f.InterestChargesLoanBank > 0.0 AND f.TotalIncome > 0.0 THEN (f.InterestChargesLoanBank / f.TotalIncome) * 100 END) AS InterestChargesLoanBank
     , Avg(CASE WHEN j.IsPupil = 1 AND f.OtherInsurancePremiumsCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.OtherInsurancePremiumsCosts / f.TotalIncome) * 100 END) AS OtherInsurancePremiumsCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.PrivateFinanceInitiativeCharges > 0.0 AND f.TotalIncome > 0.0 THEN (f.PrivateFinanceInitiativeCharges / f.TotalIncome) * 100 END) AS PrivateFinanceInitiativeCharges
     , Avg(CASE WHEN j.IsPupil = 1 AND f.RentRatesCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.RentRatesCosts / f.TotalIncome) * 100 END) AS RentRatesCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.SpecialFacilitiesCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.SpecialFacilitiesCosts / f.TotalIncome) * 100 END) AS SpecialFacilitiesCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.StaffDevelopmentTrainingCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.StaffDevelopmentTrainingCosts / f.TotalIncome) * 100 END) AS StaffDevelopmentTrainingCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.StaffRelatedInsuranceCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.StaffRelatedInsuranceCosts / f.TotalIncome) * 100 END) AS StaffRelatedInsuranceCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.SupplyTeacherInsurableCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.SupplyTeacherInsurableCosts / f.TotalIncome) * 100 END) AS SupplyTeacherInsurableCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.CommunityFocusedSchoolStaff > 0.0 AND f.TotalIncome > 0.0 THEN (f.CommunityFocusedSchoolStaff / f.TotalIncome) * 100 END) AS CommunityFocusedSchoolStaff
     , Avg(CASE WHEN j.IsPupil = 1 AND f.CommunityFocusedSchoolCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.CommunityFocusedSchoolCosts / f.TotalIncome) * 100 END) AS CommunityFocusedSchoolCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.AdministrativeSuppliesNonEducationalCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.AdministrativeSuppliesNonEducationalCosts / f.TotalIncome) * 100 END) AS AdministrativeSuppliesNonEducationalCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.TotalPremisesStaffServiceCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.TotalPremisesStaffServiceCosts / f.TotalIncome) * 100 END) AS TotalPremisesStaffServiceCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.CleaningCaretakingCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.CleaningCaretakingCosts / f.TotalIncome) * 100 END) AS CleaningCaretakingCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.MaintenancePremisesCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.MaintenancePremisesCosts / f.TotalIncome) * 100 END) AS MaintenancePremisesCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.OtherOccupationCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.OtherOccupationCosts / f.TotalIncome) * 100 END) AS OtherOccupationCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.PremisesStaffCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.PremisesStaffCosts / f.TotalIncome) * 100 END) AS PremisesStaffCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.TotalUtilitiesCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.TotalUtilitiesCosts / f.TotalIncome) * 100 END) AS TotalUtilitiesCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.EnergyCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.EnergyCosts / f.TotalIncome) * 100 END) AS EnergyCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.WaterSewerageCosts > 0.0 AND f.TotalIncome > 0.0 THEN (f.WaterSewerageCosts / f.TotalIncome) * 100 END) AS WaterSewerageCosts
FROM ComparatorSet cs
         CROSS APPLY (
             SELECT ComparatorURN, 1 AS IsPupil, 0 AS IsBuilding
             FROM OPENJSON(cs.Pupil) WITH (ComparatorURN nvarchar(6) '$')
             UNION ALL
             SELECT ComparatorURN, 0 AS IsPupil, 1 AS IsBuilding
             FROM OPENJSON(cs.Building) WITH (ComparatorURN nvarchar(6) '$')
         ) j
         INNER JOIN Financial f
                    ON f.RunType = 'default'
                        AND f.RunId = cs.RunId
                        AND f.URN = j.ComparatorURN
WHERE cs.RunType = 'default'
GROUP BY cs.URN
       , cs.RunId
GO

DROP VIEW IF EXISTS VW_ExpenditureSchoolDefaultComparatorAvgPerUnit
GO

CREATE VIEW VW_ExpenditureSchoolDefaultComparatorAvgPerUnit AS
SELECT cs.URN
     , cs.RunId
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TotalExpenditure > 0.0 AND f.TotalPupils > 0.0 THEN f.TotalExpenditure / f.TotalPupils END) AS TotalExpenditure
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TotalTeachingSupportStaffCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.TotalTeachingSupportStaffCosts / f.TotalPupils END) AS TotalTeachingSupportStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TeachingStaffCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.TeachingStaffCosts / f.TotalPupils END) AS TeachingStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.SupplyTeachingStaffCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.SupplyTeachingStaffCosts / f.TotalPupils END) AS SupplyTeachingStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.EducationalConsultancyCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.EducationalConsultancyCosts / f.TotalPupils END) AS EducationalConsultancyCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.EducationSupportStaffCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.EducationSupportStaffCosts / f.TotalPupils END) AS EducationSupportStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.AgencySupplyTeachingStaffCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.AgencySupplyTeachingStaffCosts / f.TotalPupils END) AS AgencySupplyTeachingStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TotalNonEducationalSupportStaffCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.TotalNonEducationalSupportStaffCosts / f.TotalPupils END) AS TotalNonEducationalSupportStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.AdministrativeClericalStaffCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.AdministrativeClericalStaffCosts / f.TotalPupils END) AS AdministrativeClericalStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.AuditorsCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.AuditorsCosts / f.TotalPupils END) AS AuditorsCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.OtherStaffCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.OtherStaffCosts / f.TotalPupils END) AS OtherStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.ProfessionalServicesNonCurriculumCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.ProfessionalServicesNonCurriculumCosts / f.TotalPupils END) AS ProfessionalServicesNonCurriculumCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TotalEducationalSuppliesCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.TotalEducationalSuppliesCosts / f.TotalPupils END) AS TotalEducationalSuppliesCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.ExaminationFeesCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.ExaminationFeesCosts / f.TotalPupils END) AS ExaminationFeesCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.LearningResourcesNonIctCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.LearningResourcesNonIctCosts / f.TotalPupils END) AS LearningResourcesNonIctCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.LearningResourcesIctCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.LearningResourcesIctCosts / f.TotalPupils END) AS LearningResourcesIctCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TotalGrossCateringCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.TotalGrossCateringCosts / f.TotalPupils END) AS TotalGrossCateringCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TotalNetCateringCostsCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.TotalNetCateringCostsCosts / f.TotalPupils END) AS TotalNetCateringCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.CateringStaffCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.CateringStaffCosts / f.TotalPupils END) AS CateringStaffCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.CateringSuppliesCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.CateringSuppliesCosts / f.TotalPupils END) AS CateringSuppliesCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.TotalOtherCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.TotalOtherCosts / f.TotalPupils END) AS TotalOtherCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.GroundsMaintenanceCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.GroundsMaintenanceCosts / f.TotalPupils END) AS GroundsMaintenanceCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.IndirectEmployeeExpenses > 0.0 AND f.TotalPupils > 0.0 THEN f.IndirectEmployeeExpenses / f.TotalPupils END) AS IndirectEmployeeExpenses
     , Avg(CASE WHEN j.IsPupil = 1 AND f.InterestChargesLoanBank > 0.0 AND f.TotalPupils > 0.0 THEN f.InterestChargesLoanBank / f.TotalPupils END) AS InterestChargesLoanBank
     , Avg(CASE WHEN j.IsPupil = 1 AND f.OtherInsurancePremiumsCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.OtherInsurancePremiumsCosts / f.TotalPupils END) AS OtherInsurancePremiumsCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.PrivateFinanceInitiativeCharges > 0.0 AND f.TotalPupils > 0.0 THEN f.PrivateFinanceInitiativeCharges / f.TotalPupils END) AS PrivateFinanceInitiativeCharges
     , Avg(CASE WHEN j.IsPupil = 1 AND f.RentRatesCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.RentRatesCosts / f.TotalPupils END) AS RentRatesCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.SpecialFacilitiesCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.SpecialFacilitiesCosts / f.TotalPupils END) AS SpecialFacilitiesCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.StaffDevelopmentTrainingCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.StaffDevelopmentTrainingCosts / f.TotalPupils END) AS StaffDevelopmentTrainingCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.StaffRelatedInsuranceCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.StaffRelatedInsuranceCosts / f.TotalPupils END) AS StaffRelatedInsuranceCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.SupplyTeacherInsurableCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.SupplyTeacherInsurableCosts / f.TotalPupils END) AS SupplyTeacherInsurableCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.CommunityFocusedSchoolStaff > 0.0 AND f.TotalPupils > 0.0 THEN f.CommunityFocusedSchoolStaff / f.TotalPupils END) AS CommunityFocusedSchoolStaff
     , Avg(CASE WHEN j.IsPupil = 1 AND f.CommunityFocusedSchoolCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.CommunityFocusedSchoolCosts / f.TotalPupils END) AS CommunityFocusedSchoolCosts
     , Avg(CASE WHEN j.IsPupil = 1 AND f.AdministrativeSuppliesNonEducationalCosts > 0.0 AND f.TotalPupils > 0.0 THEN f.AdministrativeSuppliesNonEducationalCosts / f.TotalPupils END) AS AdministrativeSuppliesNonEducationalCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.TotalPremisesStaffServiceCosts > 0.0 AND f.TotalInternalFloorArea > 0.0 THEN f.TotalPremisesStaffServiceCosts / f.TotalInternalFloorArea END) AS TotalPremisesStaffServiceCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.CleaningCaretakingCosts > 0.0 AND f.TotalInternalFloorArea > 0.0 THEN f.CleaningCaretakingCosts / f.TotalInternalFloorArea END) AS CleaningCaretakingCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.MaintenancePremisesCosts > 0.0 AND f.TotalInternalFloorArea > 0.0 THEN f.MaintenancePremisesCosts / f.TotalInternalFloorArea END) AS MaintenancePremisesCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.OtherOccupationCosts > 0.0 AND f.TotalInternalFloorArea > 0.0 THEN f.OtherOccupationCosts / f.TotalInternalFloorArea END) AS OtherOccupationCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.PremisesStaffCosts > 0.0 AND f.TotalInternalFloorArea > 0.0 THEN f.PremisesStaffCosts / f.TotalInternalFloorArea END) AS PremisesStaffCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.TotalUtilitiesCosts > 0.0 AND f.TotalInternalFloorArea > 0.0 THEN f.TotalUtilitiesCosts / f.TotalInternalFloorArea END) AS TotalUtilitiesCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.EnergyCosts > 0.0 AND f.TotalInternalFloorArea > 0.0 THEN f.EnergyCosts / f.TotalInternalFloorArea END) AS EnergyCosts
     , Avg(CASE WHEN j.IsBuilding = 1 AND f.WaterSewerageCosts > 0.0 AND f.TotalInternalFloorArea > 0.0 THEN f.WaterSewerageCosts / f.TotalInternalFloorArea END) AS WaterSewerageCosts
FROM ComparatorSet cs
         CROSS APPLY (
             SELECT ComparatorURN, 1 AS IsPupil, 0 AS IsBuilding
             FROM OPENJSON(cs.Pupil) WITH (ComparatorURN nvarchar(6) '$')
             UNION ALL
             SELECT ComparatorURN, 0 AS IsPupil, 1 AS IsBuilding
             FROM OPENJSON(cs.Building) WITH (ComparatorURN nvarchar(6) '$')
         ) j
         INNER JOIN Financial f
                    ON f.RunType = 'default'
                        AND f.RunId = cs.RunId
                        AND f.URN = j.ComparatorURN
WHERE cs.RunType = 'default'
GROUP BY cs.URN
       , cs.RunId
GO
