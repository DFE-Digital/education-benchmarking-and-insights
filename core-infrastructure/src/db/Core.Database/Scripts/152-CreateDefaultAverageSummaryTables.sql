IF OBJECT_ID(N'dbo.SchoolExpenditureComparatorAve', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.SchoolExpenditureComparatorAve
    (
        Dimension                                 nvarchar(32) NOT NULL,
        URN                                       nvarchar(6)  NOT NULL,
        RunId                                     nvarchar(50) NOT NULL,
        TotalExpenditure                          float        NULL,
        TotalTeachingSupportStaffCosts            float        NULL,
        TeachingStaffCosts                        float        NULL,
        SupplyTeachingStaffCosts                  float        NULL,
        EducationalConsultancyCosts               float        NULL,
        EducationSupportStaffCosts                float        NULL,
        AgencySupplyTeachingStaffCosts            float        NULL,
        TotalNonEducationalSupportStaffCosts      float        NULL,
        AdministrativeClericalStaffCosts          float        NULL,
        AuditorsCosts                             float        NULL,
        OtherStaffCosts                           float        NULL,
        ProfessionalServicesNonCurriculumCosts    float        NULL,
        TotalEducationalSuppliesCosts             float        NULL,
        ExaminationFeesCosts                      float        NULL,
        LearningResourcesNonIctCosts              float        NULL,
        LearningResourcesIctCosts                 float        NULL,
        TotalGrossCateringCosts                   float        NULL,
        TotalNetCateringCosts                     float        NULL,
        CateringStaffCosts                        float        NULL,
        CateringSuppliesCosts                     float        NULL,
        TotalOtherCosts                           float        NULL,
        GroundsMaintenanceCosts                   float        NULL,
        IndirectEmployeeExpenses                  float        NULL,
        InterestChargesLoanBank                   float        NULL,
        OtherInsurancePremiumsCosts               float        NULL,
        PrivateFinanceInitiativeCharges           float        NULL,
        RentRatesCosts                            float        NULL,
        SpecialFacilitiesCosts                    float        NULL,
        StaffDevelopmentTrainingCosts             float        NULL,
        StaffRelatedInsuranceCosts                float        NULL,
        SupplyTeacherInsurableCosts               float        NULL,
        CommunityFocusedSchoolStaff               float        NULL,
        CommunityFocusedSchoolCosts               float        NULL,
        AdministrativeSuppliesNonEducationalCosts float        NULL,
        TotalPremisesStaffServiceCosts            float        NULL,
        CleaningCaretakingCosts                   float        NULL,
        MaintenancePremisesCosts                  float        NULL,
        OtherOccupationCosts                      float        NULL,
        PremisesStaffCosts                        float        NULL,
        TotalUtilitiesCosts                       float        NULL,
        EnergyCosts                               float        NULL,
        WaterSewerageCosts                        float        NULL,
        CONSTRAINT PK_SchoolExpenditureComparatorAve PRIMARY KEY CLUSTERED (Dimension, URN, RunId)
    );
END;
GO

IF OBJECT_ID(N'dbo.SchoolExpenditureNationalAve', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.SchoolExpenditureNationalAve
    (
        Dimension                                 nvarchar(32) NOT NULL,
        OverallPhase                              nvarchar(50) NOT NULL,
        FinanceType                               nvarchar(50) NOT NULL,
        RunId                                     nvarchar(50) NOT NULL,
        TotalExpenditure                          float        NULL,
        TotalTeachingSupportStaffCosts            float        NULL,
        TeachingStaffCosts                        float        NULL,
        SupplyTeachingStaffCosts                  float        NULL,
        EducationalConsultancyCosts               float        NULL,
        EducationSupportStaffCosts                float        NULL,
        AgencySupplyTeachingStaffCosts            float        NULL,
        TotalNonEducationalSupportStaffCosts      float        NULL,
        AdministrativeClericalStaffCosts          float        NULL,
        AuditorsCosts                             float        NULL,
        OtherStaffCosts                           float        NULL,
        ProfessionalServicesNonCurriculumCosts    float        NULL,
        TotalEducationalSuppliesCosts             float        NULL,
        ExaminationFeesCosts                      float        NULL,
        LearningResourcesNonIctCosts              float        NULL,
        LearningResourcesIctCosts                 float        NULL,
        TotalGrossCateringCosts                   float        NULL,
        TotalNetCateringCosts                     float        NULL,
        CateringStaffCosts                        float        NULL,
        CateringSuppliesCosts                     float        NULL,
        TotalOtherCosts                           float        NULL,
        GroundsMaintenanceCosts                   float        NULL,
        IndirectEmployeeExpenses                  float        NULL,
        InterestChargesLoanBank                   float        NULL,
        OtherInsurancePremiumsCosts               float        NULL,
        PrivateFinanceInitiativeCharges           float        NULL,
        RentRatesCosts                            float        NULL,
        SpecialFacilitiesCosts                    float        NULL,
        StaffDevelopmentTrainingCosts             float        NULL,
        StaffRelatedInsuranceCosts                float        NULL,
        SupplyTeacherInsurableCosts               float        NULL,
        CommunityFocusedSchoolStaff               float        NULL,
        CommunityFocusedSchoolCosts               float        NULL,
        AdministrativeSuppliesNonEducationalCosts float        NULL,
        TotalPremisesStaffServiceCosts            float        NULL,
        CleaningCaretakingCosts                   float        NULL,
        MaintenancePremisesCosts                  float        NULL,
        OtherOccupationCosts                      float        NULL,
        PremisesStaffCosts                        float        NULL,
        TotalUtilitiesCosts                       float        NULL,
        EnergyCosts                               float        NULL,
        WaterSewerageCosts                        float        NULL,
        CONSTRAINT PK_SchoolExpenditureNationalAve PRIMARY KEY CLUSTERED (Dimension, OverallPhase, FinanceType, RunId)
    );
END;
GO

IF OBJECT_ID(N'dbo.SchoolIncomeComparatorAve', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.SchoolIncomeComparatorAve
    (
        Dimension                            nvarchar(32) NOT NULL,
        URN                                  nvarchar(6)  NOT NULL,
        RunId                                nvarchar(50) NOT NULL,
        TotalIncome                          float        NULL,
        TotalGrantFunding                    float        NULL,
        TotalSelfGeneratedFunding            float        NULL,
        DirectRevenueFinancing               float        NULL,
        DirectGrants                         float        NULL,
        PrePost16Funding                     float        NULL,
        OtherDfeGrants                       float        NULL,
        OtherIncomeGrants                    float        NULL,
        GovernmentSource                     float        NULL,
        CommunityGrants                      float        NULL,
        Academies                            float        NULL,
        IncomeFacilitiesServices             float        NULL,
        IncomeCateringServices               float        NULL,
        DonationsVoluntaryFunds              float        NULL,
        ReceiptsSupplyTeacherInsuranceClaims float        NULL,
        InvestmentIncome                     float        NULL,
        OtherSelfGeneratedIncome             float        NULL,
        CONSTRAINT PK_SchoolIncomeComparatorAve PRIMARY KEY CLUSTERED (Dimension, URN, RunId)
    );
END;
GO

IF OBJECT_ID(N'dbo.SchoolIncomeNationalAve', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.SchoolIncomeNationalAve
    (
        Dimension                            nvarchar(32) NOT NULL,
        OverallPhase                         nvarchar(50) NOT NULL,
        FinanceType                          nvarchar(50) NOT NULL,
        RunId                                nvarchar(50) NOT NULL,
        TotalIncome                          float        NULL,
        TotalGrantFunding                    float        NULL,
        TotalSelfGeneratedFunding            float        NULL,
        DirectRevenueFinancing               float        NULL,
        DirectGrants                         float        NULL,
        PrePost16Funding                     float        NULL,
        OtherDfeGrants                       float        NULL,
        OtherIncomeGrants                    float        NULL,
        GovernmentSource                     float        NULL,
        CommunityGrants                      float        NULL,
        Academies                            float        NULL,
        IncomeFacilitiesServices             float        NULL,
        IncomeCateringServices               float        NULL,
        DonationsVoluntaryFunds              float        NULL,
        ReceiptsSupplyTeacherInsuranceClaims float        NULL,
        InvestmentIncome                     float        NULL,
        OtherSelfGeneratedIncome             float        NULL,
        CONSTRAINT PK_SchoolIncomeNationalAve PRIMARY KEY CLUSTERED (Dimension, OverallPhase, FinanceType, RunId)
    );
END;
GO

IF OBJECT_ID(N'dbo.SchoolBalanceComparatorAve', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.SchoolBalanceComparatorAve
    (
        Dimension      nvarchar(32) NOT NULL,
        URN            nvarchar(6)  NOT NULL,
        RunId          nvarchar(50) NOT NULL,
        InYearBalance  float        NULL,
        RevenueReserve float        NULL,
        CONSTRAINT PK_SchoolBalanceComparatorAve PRIMARY KEY CLUSTERED (Dimension, URN, RunId)
    );
END;
GO

IF OBJECT_ID(N'dbo.SchoolBalanceNationalAve', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.SchoolBalanceNationalAve
    (
        Dimension      nvarchar(32) NOT NULL,
        OverallPhase   nvarchar(50) NOT NULL,
        FinanceType    nvarchar(50) NOT NULL,
        RunId          nvarchar(50) NOT NULL,
        InYearBalance  float        NULL,
        RevenueReserve float        NULL,
        CONSTRAINT PK_SchoolBalanceNationalAve PRIMARY KEY CLUSTERED (Dimension, OverallPhase, FinanceType, RunId)
    );
END;
GO

IF OBJECT_ID(N'dbo.SchoolCensusComparatorAve', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.SchoolCensusComparatorAve
    (
        Dimension                         nvarchar(32) NOT NULL,
        URN                               nvarchar(6)  NOT NULL,
        RunId                             nvarchar(50) NOT NULL,
        TotalPupils                       float        NULL,
        Workforce                         float        NULL,
        WorkforceHeadcount                float        NULL,
        Teachers                          float        NULL,
        SeniorLeadership                  float        NULL,
        TeachingAssistant                 float        NULL,
        NonClassroomSupportStaff          float        NULL,
        AuxiliaryStaff                    float        NULL,
        PercentTeacherWithQualifiedStatus float        NULL,
        CONSTRAINT PK_SchoolCensusComparatorAve PRIMARY KEY CLUSTERED (Dimension, URN, RunId)
    );
END;
GO

IF OBJECT_ID(N'dbo.SchoolCensusNationalAve', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.SchoolCensusNationalAve
    (
        Dimension                         nvarchar(32) NOT NULL,
        OverallPhase                      nvarchar(50) NOT NULL,
        FinanceType                       nvarchar(50) NOT NULL,
        RunId                             nvarchar(50) NOT NULL,
        TotalPupils                       float        NULL,
        Workforce                         float        NULL,
        WorkforceHeadcount                float        NULL,
        Teachers                          float        NULL,
        SeniorLeadership                  float        NULL,
        TeachingAssistant                 float        NULL,
        NonClassroomSupportStaff          float        NULL,
        AuxiliaryStaff                    float        NULL,
        PercentTeacherWithQualifiedStatus float        NULL,
        CONSTRAINT PK_SchoolCensusNationalAve PRIMARY KEY CLUSTERED (Dimension, OverallPhase, FinanceType, RunId)
    );
END;
GO
