CREATE OR ALTER PROCEDURE dbo.usp_RefreshDefaultAverageTables
    @RunId nvarchar(50) = NULL
WITH RECOMPILE
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    CREATE TABLE #PupilComparators
    (
        URN           nvarchar(6)  NOT NULL,
        RunId         nvarchar(50) NOT NULL,
        ComparatorURN nvarchar(6)  NOT NULL
    );

    CREATE TABLE #BuildingComparators
    (
        URN           nvarchar(6)  NOT NULL,
        RunId         nvarchar(50) NOT NULL,
        ComparatorURN nvarchar(6)  NOT NULL
    );

    INSERT INTO #PupilComparators (URN, RunId, ComparatorURN)
    SELECT cs.URN, cs.RunId, j.ComparatorURN
    FROM dbo.ComparatorSet cs
    CROSS APPLY OPENJSON(cs.Pupil) WITH (ComparatorURN nvarchar(6) '$') j
    WHERE cs.RunType = N'default'
      AND (@RunId IS NULL OR cs.RunId = @RunId);

    INSERT INTO #BuildingComparators (URN, RunId, ComparatorURN)
    SELECT cs.URN, cs.RunId, j.ComparatorURN
    FROM dbo.ComparatorSet cs
    CROSS APPLY OPENJSON(cs.Building) WITH (ComparatorURN nvarchar(6) '$') j
    WHERE cs.RunType = N'default'
      AND (@RunId IS NULL OR cs.RunId = @RunId);

    CREATE CLUSTERED INDEX IX_PupilComparators ON #PupilComparators (RunId, ComparatorURN, URN);
    CREATE CLUSTERED INDEX IX_BuildingComparators ON #BuildingComparators (RunId, ComparatorURN, URN);

    BEGIN TRANSACTION;

    IF @RunId IS NULL
    BEGIN
        DELETE FROM dbo.SchoolExpenditureComparatorAve;
        DELETE FROM dbo.SchoolExpenditureNationalAve;
        DELETE FROM dbo.SchoolIncomeComparatorAve;
        DELETE FROM dbo.SchoolIncomeNationalAve;
        DELETE FROM dbo.SchoolBalanceComparatorAve;
        DELETE FROM dbo.SchoolBalanceNationalAve;
        DELETE FROM dbo.SchoolCensusComparatorAve;
        DELETE FROM dbo.SchoolCensusNationalAve;
    END
    ELSE
    BEGIN
        DELETE FROM dbo.SchoolExpenditureComparatorAve WHERE RunId = @RunId;
        DELETE FROM dbo.SchoolExpenditureNationalAve WHERE RunId = @RunId;
        DELETE FROM dbo.SchoolIncomeComparatorAve WHERE RunId = @RunId;
        DELETE FROM dbo.SchoolIncomeNationalAve WHERE RunId = @RunId;
        DELETE FROM dbo.SchoolBalanceComparatorAve WHERE RunId = @RunId;
        DELETE FROM dbo.SchoolBalanceNationalAve WHERE RunId = @RunId;
        DELETE FROM dbo.SchoolCensusComparatorAve WHERE RunId = @RunId;
        DELETE FROM dbo.SchoolCensusNationalAve WHERE RunId = @RunId;
    END;

    -- 1. Expenditure Comparator Averages (4 dimensions)
    ;WITH ExpNormalised AS (
        SELECT N'Actual' AS Dimension, URN, RunId, OverallPhase, FinanceType,
               TotalExpenditure, TotalTeachingSupportStaffCosts, TeachingStaffCosts, SupplyTeachingStaffCosts,
               EducationalConsultancyCosts, EducationSupportStaffCosts, AgencySupplyTeachingStaffCosts,
               TotalNonEducationalSupportStaffCosts, AdministrativeClericalStaffCosts, AuditorsCosts, OtherStaffCosts,
               ProfessionalServicesNonCurriculumCosts, TotalEducationalSuppliesCosts, ExaminationFeesCosts,
               LearningResourcesNonIctCosts, LearningResourcesIctCosts, TotalGrossCateringCosts, TotalNetCateringCosts,
               CateringStaffCosts, CateringSuppliesCosts, TotalOtherCosts, GroundsMaintenanceCosts, IndirectEmployeeExpenses,
               InterestChargesLoanBank, OtherInsurancePremiumsCosts, PrivateFinanceInitiativeCharges, RentRatesCosts,
               SpecialFacilitiesCosts, StaffDevelopmentTrainingCosts, StaffRelatedInsuranceCosts, SupplyTeacherInsurableCosts,
               CommunityFocusedSchoolStaff, CommunityFocusedSchoolCosts, AdministrativeSuppliesNonEducationalCosts,
               TotalPremisesStaffServiceCosts, CleaningCaretakingCosts, MaintenancePremisesCosts, OtherOccupationCosts,
               PremisesStaffCosts, TotalUtilitiesCosts, EnergyCosts, WaterSewerageCosts
        FROM dbo.VW_ExpenditureSchoolDefaultNormalisedActual WHERE (@RunId IS NULL OR RunId = @RunId)
        UNION ALL
        SELECT N'PercentExpenditure', URN, RunId, OverallPhase, FinanceType,
               TotalExpenditure, TotalTeachingSupportStaffCosts, TeachingStaffCosts, SupplyTeachingStaffCosts,
               EducationalConsultancyCosts, EducationSupportStaffCosts, AgencySupplyTeachingStaffCosts,
               TotalNonEducationalSupportStaffCosts, AdministrativeClericalStaffCosts, AuditorsCosts, OtherStaffCosts,
               ProfessionalServicesNonCurriculumCosts, TotalEducationalSuppliesCosts, ExaminationFeesCosts,
               LearningResourcesNonIctCosts, LearningResourcesIctCosts, TotalGrossCateringCosts, TotalNetCateringCosts,
               CateringStaffCosts, CateringSuppliesCosts, TotalOtherCosts, GroundsMaintenanceCosts, IndirectEmployeeExpenses,
               InterestChargesLoanBank, OtherInsurancePremiumsCosts, PrivateFinanceInitiativeCharges, RentRatesCosts,
               SpecialFacilitiesCosts, StaffDevelopmentTrainingCosts, StaffRelatedInsuranceCosts, SupplyTeacherInsurableCosts,
               CommunityFocusedSchoolStaff, CommunityFocusedSchoolCosts, AdministrativeSuppliesNonEducationalCosts,
               TotalPremisesStaffServiceCosts, CleaningCaretakingCosts, MaintenancePremisesCosts, OtherOccupationCosts,
               PremisesStaffCosts, TotalUtilitiesCosts, EnergyCosts, WaterSewerageCosts
        FROM dbo.VW_ExpenditureSchoolDefaultNormalisedPercentExpenditure WHERE (@RunId IS NULL OR RunId = @RunId)
        UNION ALL
        SELECT N'PercentIncome', URN, RunId, OverallPhase, FinanceType,
               TotalExpenditure, TotalTeachingSupportStaffCosts, TeachingStaffCosts, SupplyTeachingStaffCosts,
               EducationalConsultancyCosts, EducationSupportStaffCosts, AgencySupplyTeachingStaffCosts,
               TotalNonEducationalSupportStaffCosts, AdministrativeClericalStaffCosts, AuditorsCosts, OtherStaffCosts,
               ProfessionalServicesNonCurriculumCosts, TotalEducationalSuppliesCosts, ExaminationFeesCosts,
               LearningResourcesNonIctCosts, LearningResourcesIctCosts, TotalGrossCateringCosts, TotalNetCateringCosts,
               CateringStaffCosts, CateringSuppliesCosts, TotalOtherCosts, GroundsMaintenanceCosts, IndirectEmployeeExpenses,
               InterestChargesLoanBank, OtherInsurancePremiumsCosts, PrivateFinanceInitiativeCharges, RentRatesCosts,
               SpecialFacilitiesCosts, StaffDevelopmentTrainingCosts, StaffRelatedInsuranceCosts, SupplyTeacherInsurableCosts,
               CommunityFocusedSchoolStaff, CommunityFocusedSchoolCosts, AdministrativeSuppliesNonEducationalCosts,
               TotalPremisesStaffServiceCosts, CleaningCaretakingCosts, MaintenancePremisesCosts, OtherOccupationCosts,
               PremisesStaffCosts, TotalUtilitiesCosts, EnergyCosts, WaterSewerageCosts
        FROM dbo.VW_ExpenditureSchoolDefaultNormalisedPercentIncome WHERE (@RunId IS NULL OR RunId = @RunId)
        UNION ALL
        SELECT N'PerUnit', URN, RunId, OverallPhase, FinanceType,
               TotalExpenditure, TotalTeachingSupportStaffCosts, TeachingStaffCosts, SupplyTeachingStaffCosts,
               EducationalConsultancyCosts, EducationSupportStaffCosts, AgencySupplyTeachingStaffCosts,
               TotalNonEducationalSupportStaffCosts, AdministrativeClericalStaffCosts, AuditorsCosts, OtherStaffCosts,
               ProfessionalServicesNonCurriculumCosts, TotalEducationalSuppliesCosts, ExaminationFeesCosts,
               LearningResourcesNonIctCosts, LearningResourcesIctCosts, TotalGrossCateringCosts, TotalNetCateringCosts,
               CateringStaffCosts, CateringSuppliesCosts, TotalOtherCosts, GroundsMaintenanceCosts, IndirectEmployeeExpenses,
               InterestChargesLoanBank, OtherInsurancePremiumsCosts, PrivateFinanceInitiativeCharges, RentRatesCosts,
               SpecialFacilitiesCosts, StaffDevelopmentTrainingCosts, StaffRelatedInsuranceCosts, SupplyTeacherInsurableCosts,
               CommunityFocusedSchoolStaff, CommunityFocusedSchoolCosts, AdministrativeSuppliesNonEducationalCosts,
               TotalPremisesStaffServiceCosts, CleaningCaretakingCosts, MaintenancePremisesCosts, OtherOccupationCosts,
               PremisesStaffCosts, TotalUtilitiesCosts, EnergyCosts, WaterSewerageCosts
        FROM dbo.VW_ExpenditureSchoolDefaultNormalisedPerUnit WHERE (@RunId IS NULL OR RunId = @RunId)
    ),
    PupilAgg AS (
        SELECT e.Dimension, s.URN, s.RunId,
               AVG(e.TotalExpenditure) AS TotalExpenditure,
               AVG(e.TotalTeachingSupportStaffCosts) AS TotalTeachingSupportStaffCosts,
               AVG(e.TeachingStaffCosts) AS TeachingStaffCosts,
               AVG(e.SupplyTeachingStaffCosts) AS SupplyTeachingStaffCosts,
               AVG(e.EducationalConsultancyCosts) AS EducationalConsultancyCosts,
               AVG(e.EducationSupportStaffCosts) AS EducationSupportStaffCosts,
               AVG(e.AgencySupplyTeachingStaffCosts) AS AgencySupplyTeachingStaffCosts,
               AVG(e.TotalNonEducationalSupportStaffCosts) AS TotalNonEducationalSupportStaffCosts,
               AVG(e.AdministrativeClericalStaffCosts) AS AdministrativeClericalStaffCosts,
               AVG(e.AuditorsCosts) AS AuditorsCosts,
               AVG(e.OtherStaffCosts) AS OtherStaffCosts,
               AVG(e.ProfessionalServicesNonCurriculumCosts) AS ProfessionalServicesNonCurriculumCosts,
               AVG(e.TotalEducationalSuppliesCosts) AS TotalEducationalSuppliesCosts,
               AVG(e.ExaminationFeesCosts) AS ExaminationFeesCosts,
               AVG(e.LearningResourcesNonIctCosts) AS LearningResourcesNonIctCosts,
               AVG(e.LearningResourcesIctCosts) AS LearningResourcesIctCosts,
               AVG(e.TotalGrossCateringCosts) AS TotalGrossCateringCosts,
               AVG(e.TotalNetCateringCosts) AS TotalNetCateringCosts,
               AVG(e.CateringStaffCosts) AS CateringStaffCosts,
               AVG(e.CateringSuppliesCosts) AS CateringSuppliesCosts,
               AVG(e.TotalOtherCosts) AS TotalOtherCosts,
               AVG(e.GroundsMaintenanceCosts) AS GroundsMaintenanceCosts,
               AVG(e.IndirectEmployeeExpenses) AS IndirectEmployeeExpenses,
               AVG(e.InterestChargesLoanBank) AS InterestChargesLoanBank,
               AVG(e.OtherInsurancePremiumsCosts) AS OtherInsurancePremiumsCosts,
               AVG(e.PrivateFinanceInitiativeCharges) AS PrivateFinanceInitiativeCharges,
               AVG(e.RentRatesCosts) AS RentRatesCosts,
               AVG(e.SpecialFacilitiesCosts) AS SpecialFacilitiesCosts,
               AVG(e.StaffDevelopmentTrainingCosts) AS StaffDevelopmentTrainingCosts,
               AVG(e.StaffRelatedInsuranceCosts) AS StaffRelatedInsuranceCosts,
               AVG(e.SupplyTeacherInsurableCosts) AS SupplyTeacherInsurableCosts,
               AVG(e.CommunityFocusedSchoolStaff) AS CommunityFocusedSchoolStaff,
               AVG(e.CommunityFocusedSchoolCosts) AS CommunityFocusedSchoolCosts,
               AVG(e.AdministrativeSuppliesNonEducationalCosts) AS AdministrativeSuppliesNonEducationalCosts
        FROM #PupilComparators s
        INNER JOIN ExpNormalised e ON e.URN = s.ComparatorURN AND e.RunId = s.RunId
        GROUP BY e.Dimension, s.URN, s.RunId
    ),
    BuildingAgg AS (
        SELECT e.Dimension, s.URN, s.RunId,
               AVG(e.TotalPremisesStaffServiceCosts) AS TotalPremisesStaffServiceCosts,
               AVG(e.CleaningCaretakingCosts) AS CleaningCaretakingCosts,
               AVG(e.MaintenancePremisesCosts) AS MaintenancePremisesCosts,
               AVG(e.OtherOccupationCosts) AS OtherOccupationCosts,
               AVG(e.PremisesStaffCosts) AS PremisesStaffCosts,
               AVG(e.TotalUtilitiesCosts) AS TotalUtilitiesCosts,
               AVG(e.EnergyCosts) AS EnergyCosts,
               AVG(e.WaterSewerageCosts) AS WaterSewerageCosts
        FROM #BuildingComparators s
        INNER JOIN ExpNormalised e ON e.URN = s.ComparatorURN AND e.RunId = s.RunId
        GROUP BY e.Dimension, s.URN, s.RunId
    )
    INSERT INTO dbo.SchoolExpenditureComparatorAve
    SELECT COALESCE(p.Dimension, b.Dimension),
           COALESCE(p.URN, b.URN),
           COALESCE(p.RunId, b.RunId),
           p.TotalExpenditure, p.TotalTeachingSupportStaffCosts, p.TeachingStaffCosts, p.SupplyTeachingStaffCosts,
           p.EducationalConsultancyCosts, p.EducationSupportStaffCosts, p.AgencySupplyTeachingStaffCosts,
           p.TotalNonEducationalSupportStaffCosts, p.AdministrativeClericalStaffCosts, p.AuditorsCosts, p.OtherStaffCosts,
           p.ProfessionalServicesNonCurriculumCosts, p.TotalEducationalSuppliesCosts, p.ExaminationFeesCosts,
           p.LearningResourcesNonIctCosts, p.LearningResourcesIctCosts, p.TotalGrossCateringCosts, p.TotalNetCateringCosts,
           p.CateringStaffCosts, p.CateringSuppliesCosts, p.TotalOtherCosts, p.GroundsMaintenanceCosts, p.IndirectEmployeeExpenses,
           p.InterestChargesLoanBank, p.OtherInsurancePremiumsCosts, p.PrivateFinanceInitiativeCharges, p.RentRatesCosts,
           p.SpecialFacilitiesCosts, p.StaffDevelopmentTrainingCosts, p.StaffRelatedInsuranceCosts, p.SupplyTeacherInsurableCosts,
           p.CommunityFocusedSchoolStaff, p.CommunityFocusedSchoolCosts, p.AdministrativeSuppliesNonEducationalCosts,
           b.TotalPremisesStaffServiceCosts, b.CleaningCaretakingCosts, b.MaintenancePremisesCosts, b.OtherOccupationCosts,
           b.PremisesStaffCosts, b.TotalUtilitiesCosts, b.EnergyCosts, b.WaterSewerageCosts
    FROM PupilAgg p
    FULL OUTER JOIN BuildingAgg b
        ON b.Dimension = p.Dimension AND b.URN = p.URN AND b.RunId = p.RunId;

    -- 2. Expenditure National Averages
    ;WITH ExpNat AS (
        SELECT N'Actual' AS Dimension, * FROM dbo.VW_ExpenditureSchoolDefaultNormalisedActual WHERE (@RunId IS NULL OR RunId = @RunId)
        UNION ALL
        SELECT N'PercentExpenditure', * FROM dbo.VW_ExpenditureSchoolDefaultNormalisedPercentExpenditure WHERE (@RunId IS NULL OR RunId = @RunId)
        UNION ALL
        SELECT N'PercentIncome', * FROM dbo.VW_ExpenditureSchoolDefaultNormalisedPercentIncome WHERE (@RunId IS NULL OR RunId = @RunId)
        UNION ALL
        SELECT N'PerUnit', * FROM dbo.VW_ExpenditureSchoolDefaultNormalisedPerUnit WHERE (@RunId IS NULL OR RunId = @RunId)
    )
    INSERT INTO dbo.SchoolExpenditureNationalAve
    SELECT Dimension, OverallPhase, FinanceType, RunId,
           AVG(TotalExpenditure), AVG(TotalTeachingSupportStaffCosts), AVG(TeachingStaffCosts), AVG(SupplyTeachingStaffCosts),
           AVG(EducationalConsultancyCosts), AVG(EducationSupportStaffCosts), AVG(AgencySupplyTeachingStaffCosts),
           AVG(TotalNonEducationalSupportStaffCosts), AVG(AdministrativeClericalStaffCosts), AVG(AuditorsCosts), AVG(OtherStaffCosts),
           AVG(ProfessionalServicesNonCurriculumCosts), AVG(TotalEducationalSuppliesCosts), AVG(ExaminationFeesCosts),
           AVG(LearningResourcesNonIctCosts), AVG(LearningResourcesIctCosts), AVG(TotalGrossCateringCosts), AVG(TotalNetCateringCosts),
           AVG(CateringStaffCosts), AVG(CateringSuppliesCosts), AVG(TotalOtherCosts), AVG(GroundsMaintenanceCosts), AVG(IndirectEmployeeExpenses),
           AVG(InterestChargesLoanBank), AVG(OtherInsurancePremiumsCosts), AVG(PrivateFinanceInitiativeCharges), AVG(RentRatesCosts),
           AVG(SpecialFacilitiesCosts), AVG(StaffDevelopmentTrainingCosts), AVG(StaffRelatedInsuranceCosts), AVG(SupplyTeacherInsurableCosts),
           AVG(CommunityFocusedSchoolStaff), AVG(CommunityFocusedSchoolCosts), AVG(AdministrativeSuppliesNonEducationalCosts),
           AVG(TotalPremisesStaffServiceCosts), AVG(CleaningCaretakingCosts), AVG(MaintenancePremisesCosts), AVG(OtherOccupationCosts),
           AVG(PremisesStaffCosts), AVG(TotalUtilitiesCosts), AVG(EnergyCosts), AVG(WaterSewerageCosts)
    FROM ExpNat
    GROUP BY Dimension, OverallPhase, FinanceType, RunId;

    -- 3. Income Comparator & National Averages
    ;WITH IncNorm AS (
        SELECT N'Actual' AS Dimension, URN, RunId, OverallPhase, FinanceType,
               TotalIncome, TotalGrantFunding, TotalSelfGeneratedFunding, DirectRevenueFinancing, DirectGrants,
               PrePost16Funding, OtherDfeGrants, OtherIncomeGrants, GovernmentSource, CommunityGrants, Academies,
               IncomeFacilitiesServices, IncomeCateringServices, DonationsVoluntaryFunds,
               ReceiptsSupplyTeacherInsuranceClaims, InvestmentIncome, OtherSelfGeneratedIncome
        FROM dbo.VW_IncomeSchoolDefaultNormalisedActual WHERE (@RunId IS NULL OR RunId = @RunId)
        UNION ALL
        SELECT N'PercentExpenditure', URN, RunId, OverallPhase, FinanceType,
               TotalIncome, TotalGrantFunding, TotalSelfGeneratedFunding, DirectRevenueFinancing, DirectGrants,
               PrePost16Funding, OtherDfeGrants, OtherIncomeGrants, GovernmentSource, CommunityGrants, Academies,
               IncomeFacilitiesServices, IncomeCateringServices, DonationsVoluntaryFunds,
               ReceiptsSupplyTeacherInsuranceClaims, InvestmentIncome, OtherSelfGeneratedIncome
        FROM dbo.VW_IncomeSchoolDefaultNormalisedPercentExpenditure WHERE (@RunId IS NULL OR RunId = @RunId)
        UNION ALL
        SELECT N'PercentIncome', URN, RunId, OverallPhase, FinanceType,
               TotalIncome, TotalGrantFunding, TotalSelfGeneratedFunding, DirectRevenueFinancing, DirectGrants,
               PrePost16Funding, OtherDfeGrants, OtherIncomeGrants, GovernmentSource, CommunityGrants, Academies,
               IncomeFacilitiesServices, IncomeCateringServices, DonationsVoluntaryFunds,
               ReceiptsSupplyTeacherInsuranceClaims, InvestmentIncome, OtherSelfGeneratedIncome
        FROM dbo.VW_IncomeSchoolDefaultNormalisedPercentIncome WHERE (@RunId IS NULL OR RunId = @RunId)
        UNION ALL
        SELECT N'PerUnit', URN, RunId, OverallPhase, FinanceType,
               TotalIncome, TotalGrantFunding, TotalSelfGeneratedFunding, DirectRevenueFinancing, DirectGrants,
               PrePost16Funding, OtherDfeGrants, OtherIncomeGrants, GovernmentSource, CommunityGrants, Academies,
               IncomeFacilitiesServices, IncomeCateringServices, DonationsVoluntaryFunds,
               ReceiptsSupplyTeacherInsuranceClaims, InvestmentIncome, OtherSelfGeneratedIncome
        FROM dbo.VW_IncomeSchoolDefaultNormalisedPerUnit WHERE (@RunId IS NULL OR RunId = @RunId)
    )
    INSERT INTO dbo.SchoolIncomeComparatorAve
    SELECT i.Dimension, s.URN, s.RunId,
           AVG(i.TotalIncome), AVG(i.TotalGrantFunding), AVG(i.TotalSelfGeneratedFunding), AVG(i.DirectRevenueFinancing),
           AVG(i.DirectGrants), AVG(i.PrePost16Funding), AVG(i.OtherDfeGrants), AVG(i.OtherIncomeGrants),
           AVG(i.GovernmentSource), AVG(i.CommunityGrants), AVG(i.Academies), AVG(i.IncomeFacilitiesServices),
           AVG(i.IncomeCateringServices), AVG(i.DonationsVoluntaryFunds), AVG(i.ReceiptsSupplyTeacherInsuranceClaims),
           AVG(i.InvestmentIncome), AVG(i.OtherSelfGeneratedIncome)
    FROM #PupilComparators s
    INNER JOIN IncNorm i ON i.URN = s.ComparatorURN AND i.RunId = s.RunId
    GROUP BY i.Dimension, s.URN, s.RunId;

    ;WITH IncNat AS (
        SELECT N'Actual' AS Dimension, * FROM dbo.VW_IncomeSchoolDefaultNormalisedActual WHERE (@RunId IS NULL OR RunId = @RunId)
        UNION ALL
        SELECT N'PercentExpenditure', * FROM dbo.VW_IncomeSchoolDefaultNormalisedPercentExpenditure WHERE (@RunId IS NULL OR RunId = @RunId)
        UNION ALL
        SELECT N'PercentIncome', * FROM dbo.VW_IncomeSchoolDefaultNormalisedPercentIncome WHERE (@RunId IS NULL OR RunId = @RunId)
        UNION ALL
        SELECT N'PerUnit', * FROM dbo.VW_IncomeSchoolDefaultNormalisedPerUnit WHERE (@RunId IS NULL OR RunId = @RunId)
    )
    INSERT INTO dbo.SchoolIncomeNationalAve
    SELECT Dimension, OverallPhase, FinanceType, RunId,
           AVG(TotalIncome), AVG(TotalGrantFunding), AVG(TotalSelfGeneratedFunding), AVG(DirectRevenueFinancing),
           AVG(DirectGrants), AVG(PrePost16Funding), AVG(OtherDfeGrants), AVG(OtherIncomeGrants),
           AVG(GovernmentSource), AVG(CommunityGrants), AVG(Academies), AVG(IncomeFacilitiesServices),
           AVG(IncomeCateringServices), AVG(DonationsVoluntaryFunds), AVG(ReceiptsSupplyTeacherInsuranceClaims),
           AVG(InvestmentIncome), AVG(OtherSelfGeneratedIncome)
    FROM IncNat
    GROUP BY Dimension, OverallPhase, FinanceType, RunId;

    -- 4. Balance Comparator & National Averages
    ;WITH BalNorm AS (
        SELECT N'Actual' AS Dimension, URN, RunId, OverallPhase, FinanceType, InYearBalance, RevenueReserve
        FROM dbo.VW_BalanceSchoolDefaultNormalisedActual WHERE (@RunId IS NULL OR RunId = @RunId)
        UNION ALL
        SELECT N'PercentExpenditure', URN, RunId, OverallPhase, FinanceType, InYearBalance, RevenueReserve
        FROM dbo.VW_BalanceSchoolDefaultNormalisedPercentExpenditure WHERE (@RunId IS NULL OR RunId = @RunId)
        UNION ALL
        SELECT N'PercentIncome', URN, RunId, OverallPhase, FinanceType, InYearBalance, RevenueReserve
        FROM dbo.VW_BalanceSchoolDefaultNormalisedPercentIncome WHERE (@RunId IS NULL OR RunId = @RunId)
        UNION ALL
        SELECT N'PerUnit', URN, RunId, OverallPhase, FinanceType, InYearBalance, RevenueReserve
        FROM dbo.VW_BalanceSchoolDefaultNormalisedPerUnit WHERE (@RunId IS NULL OR RunId = @RunId)
    )
    INSERT INTO dbo.SchoolBalanceComparatorAve
    SELECT b.Dimension, s.URN, s.RunId, AVG(b.InYearBalance), AVG(b.RevenueReserve)
    FROM #PupilComparators s
    INNER JOIN BalNorm b ON b.URN = s.ComparatorURN AND b.RunId = s.RunId
    GROUP BY b.Dimension, s.URN, s.RunId;

    ;WITH BalNat AS (
        SELECT N'Actual' AS Dimension, * FROM dbo.VW_BalanceSchoolDefaultNormalisedActual WHERE (@RunId IS NULL OR RunId = @RunId)
        UNION ALL
        SELECT N'PercentExpenditure', * FROM dbo.VW_BalanceSchoolDefaultNormalisedPercentExpenditure WHERE (@RunId IS NULL OR RunId = @RunId)
        UNION ALL
        SELECT N'PercentIncome', * FROM dbo.VW_BalanceSchoolDefaultNormalisedPercentIncome WHERE (@RunId IS NULL OR RunId = @RunId)
        UNION ALL
        SELECT N'PerUnit', * FROM dbo.VW_BalanceSchoolDefaultNormalisedPerUnit WHERE (@RunId IS NULL OR RunId = @RunId)
    )
    INSERT INTO dbo.SchoolBalanceNationalAve
    SELECT Dimension, OverallPhase, FinanceType, RunId, AVG(InYearBalance), AVG(RevenueReserve)
    FROM BalNat
    GROUP BY Dimension, OverallPhase, FinanceType, RunId;

    -- 5. Census Comparator & National Averages
    ;WITH CenNorm AS (
        SELECT N'Total' AS Dimension, URN, RunId, OverallPhase, FinanceType,
               TotalPupils, Workforce, WorkforceHeadcount, Teachers, SeniorLeadership,
               TeachingAssistant, NonClassroomSupportStaff, AuxiliaryStaff, PercentTeacherWithQualifiedStatus
        FROM dbo.VW_CensusSchoolDefaultNormalisedTotal WHERE (@RunId IS NULL OR RunId = @RunId)
        UNION ALL
        SELECT N'HeadcountPerFte', URN, RunId, OverallPhase, FinanceType,
               TotalPupils, Workforce, WorkforceHeadcount, Teachers, SeniorLeadership,
               TeachingAssistant, NonClassroomSupportStaff, AuxiliaryStaff, PercentTeacherWithQualifiedStatus
        FROM dbo.VW_CensusSchoolDefaultNormalisedHeadcountPerFte WHERE (@RunId IS NULL OR RunId = @RunId)
        UNION ALL
        SELECT N'PercentWorkforce', URN, RunId, OverallPhase, FinanceType,
               TotalPupils, Workforce, WorkforceHeadcount, Teachers, SeniorLeadership,
               TeachingAssistant, NonClassroomSupportStaff, AuxiliaryStaff, PercentTeacherWithQualifiedStatus
        FROM dbo.VW_CensusSchoolDefaultNormalisedPercentWorkforce WHERE (@RunId IS NULL OR RunId = @RunId)
        UNION ALL
        SELECT N'PupilsPerStaffRole', URN, RunId, OverallPhase, FinanceType,
               TotalPupils, Workforce, WorkforceHeadcount, Teachers, SeniorLeadership,
               TeachingAssistant, NonClassroomSupportStaff, AuxiliaryStaff, PercentTeacherWithQualifiedStatus
        FROM dbo.VW_CensusSchoolDefaultNormalisedPupilsPerStaffRole WHERE (@RunId IS NULL OR RunId = @RunId)
    )
    INSERT INTO dbo.SchoolCensusComparatorAve
    SELECT c.Dimension, s.URN, s.RunId,
           AVG(c.TotalPupils), AVG(c.Workforce), AVG(c.WorkforceHeadcount), AVG(c.Teachers),
           AVG(c.SeniorLeadership), AVG(c.TeachingAssistant), AVG(c.NonClassroomSupportStaff),
           AVG(c.AuxiliaryStaff), AVG(c.PercentTeacherWithQualifiedStatus)
    FROM #PupilComparators s
    INNER JOIN CenNorm c ON c.URN = s.ComparatorURN AND c.RunId = s.RunId
    GROUP BY c.Dimension, s.URN, s.RunId;

    ;WITH CenNat AS (
        SELECT N'Total' AS Dimension, * FROM dbo.VW_CensusSchoolDefaultNormalisedTotal WHERE (@RunId IS NULL OR RunId = @RunId)
        UNION ALL
        SELECT N'HeadcountPerFte', * FROM dbo.VW_CensusSchoolDefaultNormalisedHeadcountPerFte WHERE (@RunId IS NULL OR RunId = @RunId)
        UNION ALL
        SELECT N'PercentWorkforce', * FROM dbo.VW_CensusSchoolDefaultNormalisedPercentWorkforce WHERE (@RunId IS NULL OR RunId = @RunId)
        UNION ALL
        SELECT N'PupilsPerStaffRole', * FROM dbo.VW_CensusSchoolDefaultNormalisedPupilsPerStaffRole WHERE (@RunId IS NULL OR RunId = @RunId)
    )
    INSERT INTO dbo.SchoolCensusNationalAve
    SELECT Dimension, OverallPhase, FinanceType, RunId,
           AVG(TotalPupils), AVG(Workforce), AVG(WorkforceHeadcount), AVG(Teachers),
           AVG(SeniorLeadership), AVG(TeachingAssistant), AVG(NonClassroomSupportStaff),
           AVG(AuxiliaryStaff), AVG(PercentTeacherWithQualifiedStatus)
    FROM CenNat
    GROUP BY Dimension, OverallPhase, FinanceType, RunId;

    COMMIT TRANSACTION;
END;
GO

IF NOT EXISTS (SELECT 1 FROM dbo.SchoolExpenditureComparatorAve)
BEGIN
    EXEC dbo.usp_RefreshDefaultAverageTables;
END;
GO
