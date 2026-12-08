using System.Collections.Concurrent;
using System.Diagnostics.CodeAnalysis;
using Microsoft.Extensions.Options;
using Microsoft.FeatureManagement;
using Moq;
using Web.App;
using Web.App.Builders;
using Web.App.Cache;
using Web.App.Domain;
using Web.App.Domain.Charts;
using Web.App.Domain.Content;
using Web.App.Domain.LocalAuthorities;
using Web.App.Domain.NonFinancial;
using Web.App.Domain.Schools;
using Web.App.Infrastructure.Apis;
using Web.App.Infrastructure.Apis.Benchmark;
using Web.App.Infrastructure.Apis.Content;
using Web.App.Infrastructure.Apis.Establishment;
using Web.App.Infrastructure.Apis.Insight;
using Web.App.Infrastructure.Apis.LocalAuthorityFinances;
using Web.App.Infrastructure.Apis.NonFinancial;
using Web.App.Infrastructure.WebAssets;
using Web.App.Services;
using Xunit.Abstractions;
using File = Web.App.Domain.Content.File;
using UriBuilder = Web.App.Builders.UriBuilder;

// ReSharper disable MemberCanBePrivate.Global
// ReSharper disable ClassNeverInstantiated.Global

namespace Web.Integration.Tests;

public class SchoolBenchmarkingWebAppClient : BenchmarkingWebAppClient
{
    public SchoolBenchmarkingWebAppClient(IMessageSink messageSink) : base(messageSink, auth =>
    {
        auth.URN = 123456;
        auth.CompanyNumber = 87654321;
        auth.Code = 123;
    })
    { }
}

public abstract class BenchmarkingWebAppClient(IMessageSink messageSink, Action<TestAuthOptions>? authCfg = null)
    : WebAppClientBase<Program>(messageSink, authCfg)
{
    public Mock<IYearsApi> YearsApi { get; } = new();
    public Mock<IEstablishmentApi> EstablishmentApi { get; } = new();
    public Mock<IFinancialPlanApi> FinancialPlanApi { get; } = new();
    public Mock<IComparatorApi> ComparatorApi { get; } = new();
    public Mock<IComparatorSetApi> ComparatorSetApi { get; } = new();
    public Mock<ICensusApi> CensusApi { get; } = new();
    public Mock<IIncomeApi> IncomeApi { get; } = new();
    public Mock<IMetricRagRatingApi> MetricRagRatingApi { get; } = new();
    public Mock<IUserDataApi> UserDataApi { get; } = new();
    public Mock<IBalanceApi> BalanceApi { get; } = new();
    public Mock<ISchoolInsightApi> SchoolInsightApi { get; } = new();
    public Mock<ITrustInsightApi> TrustInsightApi { get; } = new();
    public Mock<ICustomDataApi> CustomDataApi { get; } = new();
    public Mock<IExpenditureApi> ExpenditureApi { get; } = new();
    public Mock<IBudgetForecastApi> BudgetForecastApi { get; } = new();
    public Mock<IHttpContextAccessor> HttpContextAccessor { get; } = new();
    public IOptions<WebAssetsOptions> WebAssetsOptions { get; } = Options.Create(new WebAssetsOptions());
    public Mock<IFeatureManager> FeatureManager { get; } = new();
    public Mock<IFilesApi> FilesApi { get; } = new();
    public Mock<ILocalAuthorityFinancesApi> LocalAuthoritiesApi { get; } = new();
    public Mock<IEducationHealthCarePlansApi> EducationHealthCarePlansApi { get; } = new();
    public Mock<ILocalAuthorityComparatorSetService> LocalAuthorityComparatorSetService { get; } = new();
    public Mock<IChartRenderingApi> ChartRenderingApi { get; } = new();
    public Mock<ICommercialResourcesApi> CommercialResourcesApi { get; } = new();
    public Mock<IBannerApi> BannerApi { get; } = new();
    public Mock<IItSpendApi> ItSpendApi { get; } = new();
    public Mock<INewsApi> NewsApi { get; } = new();
    public Mock<ISchoolApi> SchoolApi { get; } = new();
    public Mock<ITrustApi> TrustApi { get; } = new();
    public Mock<ILocalAuthorityApi> LocalAuthorityApi { get; } = new();

    public IOptions<CacheOptions> CacheOptions { get; } = Options.Create(new CacheOptions
    {
        ReturnYears = new CacheSettings
        {
            Disabled = true
        },
        CommercialResources = new CacheSettings
        {
            Disabled = true
        },
        Banners = new CacheSettings
        {
            Disabled = true
        }
    });

    public IUriBuilder UriBuilder { get; } = new UriBuilder(Options.Create(new UriOptions
    {
        GiasBaseUrl = "https://www.get-information-schools.service.gov.uk/",
        CompareSchoolPerformanceBaseUrl = "https://www.compare-school-performance.service.gov.uk/"
    }));

    protected override void Configure(IServiceCollection services)
    {
        services.AddDistributedMemoryCache();
        services.AddSingleton(YearsApi.Object);
        services.AddSingleton(EstablishmentApi.Object);
        services.AddSingleton(FinancialPlanApi.Object);
        services.AddSingleton(ComparatorApi.Object);
        services.AddSingleton(ComparatorSetApi.Object);
        services.AddSingleton(UserDataApi.Object);
        services.AddSingleton(CensusApi.Object);
        services.AddSingleton(IncomeApi.Object);
        services.AddSingleton(MetricRagRatingApi.Object);
        services.AddSingleton(BalanceApi.Object);
        services.AddSingleton(SchoolInsightApi.Object);
        services.AddSingleton(TrustInsightApi.Object);
        services.AddSingleton(CustomDataApi.Object);
        services.AddSingleton(ExpenditureApi.Object);
        services.AddSingleton(BudgetForecastApi.Object);
        services.AddSingleton(HttpContextAccessor.Object);
        services.AddSingleton(WebAssetsOptions);
        services.AddSingleton(FeatureManager.Object);
        services.AddSingleton(FilesApi.Object);
        services.AddSingleton(LocalAuthoritiesApi.Object);
        services.AddSingleton(EducationHealthCarePlansApi.Object);
        services.AddSingleton(LocalAuthorityComparatorSetService.Object);
        services.AddSingleton(ChartRenderingApi.Object);
        services.AddSingleton(CommercialResourcesApi.Object);
        services.AddSingleton(BannerApi.Object);
        services.AddSingleton(ItSpendApi.Object);
        services.AddSingleton(SchoolApi.Object);
        services.AddSingleton(NewsApi.Object);
        services.AddSingleton(TrustApi.Object);
        services.AddSingleton(LocalAuthorityApi.Object);
        services.AddSingleton(CacheOptions);
        services.AddSingleton(CacheOptions);
        services.AddSingleton(UriBuilder);

        EnableFeatures();
    }

    private void EnableFeatures(params string[] ignoreFeatures)
    {
        var features = new[]
        {
            FeatureFlags.HighExecutivePay,
            FeatureFlags.SchoolSpendingPrioritiesSsrCharts,
            FeatureFlags.CfrItSpendBreakdown,
            FeatureFlags.News,
            FeatureFlags.TrustItSpendBreakdown,
            FeatureFlags.FbisForTrust,
            FeatureFlags.LocalAuthorityHomepageV2,
            FeatureFlags.KS4ProgressBanding,
            FeatureFlags.KS4ProgressBandingSchoolHome,
            FeatureFlags.SeniorLeadership,
            FeatureFlags.SchoolComparisonFilter,
            FeatureFlags.LocalAuthorityRiskIndicators,
            FeatureFlags.Attainment8,
            FeatureFlags.SchoolCensusSsrCharts
        };

        foreach (var feature in features.Where(x => !ignoreFeatures.Contains(x)))
        {
            FeatureManager.Setup(fm => fm.IsEnabledAsync(feature))
                .ReturnsAsync(true);
        }
    }

    public BenchmarkingWebAppClient SetupDisableFeatureFlags(params string[] features)
    {
        FeatureManager.Reset();

        EnableFeatures(features);

        foreach (var feature in features)
        {
            FeatureManager.Setup(fm => fm.IsEnabledAsync(feature))
                .ReturnsAsync(false);
        }

        return this;
    }

    public BenchmarkingWebAppClient SetupWebAssetsOptions(string? filesBaseUrl = null)
    {
        WebAssetsOptions.Value.FilesBaseUrl = filesBaseUrl;
        return this;
    }

    public BenchmarkingWebAppClient SetupFiles(File[]? files = null, File? file = null)
    {
        FilesApi.Reset();
        FilesApi.Setup(api => api.GetTransparencyFiles()).ReturnsAsync(ApiResult.Ok(files));
        FilesApi.Setup(api => api.GetLocalAuthorityRiskScores(It.IsAny<string>())).ReturnsAsync(file != null ? ApiResult.Ok(file) : ApiResult.NotFound());
        return this;
    }

    public BenchmarkingWebAppClient SetupEstablishment(SuggestOutput<Trust> trustTestData)
    {
        EstablishmentApi.Reset();
        EstablishmentApi.Setup(api => api.SuggestTrusts(It.IsAny<string>(), It.IsAny<string[]?>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(trustTestData));
        return this;
    }

    public BenchmarkingWebAppClient SetupEstablishment(School school)
    {
        EstablishmentApi.Reset();
        EstablishmentApi.Setup(api => api.GetSchool(school.URN, It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(school));
        return this;
    }

    public BenchmarkingWebAppClient SetupEstablishment(Trust trust)
    {
        EstablishmentApi.Reset();
        EstablishmentApi.Setup(api => api.GetTrust(trust.CompanyNumber, It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(trust));
        return this;
    }

    public BenchmarkingWebAppClient SetupEstablishment(Trust trust, TrustSchool[] schools)
    {
        EstablishmentApi.Reset();
        trust.Schools = schools;
        EstablishmentApi.Setup(api => api.GetTrust(trust.CompanyNumber, It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(trust));
        return this;
    }

    public BenchmarkingWebAppClient SetupEstablishment(App.Domain.LocalAuthorities.LocalAuthority authority)
    {
        EstablishmentApi.Reset();
        EstablishmentApi.Setup(api => api.GetLocalAuthority(authority.Code, It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(authority));

        LocalAuthorityApi.Reset();
        LocalAuthorityApi.Setup(api => api.SingleAsync(authority.Code, It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(authority));

        return this;
    }

    public BenchmarkingWebAppClient SetupEstablishment(App.Domain.LocalAuthorities.LocalAuthority authority, App.Domain.LocalAuthorities.LocalAuthoritySchool[] schools)
    {
        EstablishmentApi.Reset();
        authority.Schools = schools;
        EstablishmentApi.Setup(api => api.GetLocalAuthority(authority.Code, It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(authority));

        LocalAuthorityApi.Reset();
        LocalAuthorityApi.Setup(api => api.SingleAsync(authority.Code, It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(authority));

        return this;
    }

    public BenchmarkingWebAppClient SetupEstablishment(
        App.Domain.LocalAuthorities.LocalAuthority authority,
        LocalAuthorityStatisticalNeighbours statisticalNeighbours,
        App.Domain.LocalAuthorities.LocalAuthority[] authorities)
    {
        SetupEstablishment(authority, []);
        EstablishmentApi.Setup(api => api.GetLocalAuthorityStatisticalNeighbours(authority.Code, It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(statisticalNeighbours));
        EstablishmentApi.Setup(api => api.GetLocalAuthorities(It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(authorities));
        return this;
    }

    public BenchmarkingWebAppClient SetupEstablishment(LocalAuthorityStatisticalNeighbours authority, App.Domain.LocalAuthorities.LocalAuthority[] authorities)
    {
        EstablishmentApi.Reset();
        EstablishmentApi.Setup(api => api.GetLocalAuthorityStatisticalNeighbours(authority.Code, It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(authority));
        EstablishmentApi.Setup(api => api.GetLocalAuthorities(It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(authorities));
        EstablishmentApi.Setup(api => api.GetLocalAuthority(It.IsAny<string>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(authorities.First()));

        LocalAuthorityApi.Reset();
        LocalAuthorityApi.Setup(api => api.SingleAsync(authority.Code, It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(authorities.First()));
        LocalAuthorityApi.Setup(api => api.QueryAsync(It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(authorities));
        LocalAuthorityApi.Setup(api => api.StatisticalNeighboursAsync(authority.Code, It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(authority));

        return this;
    }

    public BenchmarkingWebAppClient SetupEstablishmentWithNotFound()
    {
        EstablishmentApi.Reset();
        EstablishmentApi.Setup(api => api.GetSchool(It.IsAny<string>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.NotFound);
        EstablishmentApi.Setup(api => api.GetTrust(It.IsAny<string>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.NotFound);
        EstablishmentApi.Setup(api => api.GetLocalAuthority(It.IsAny<string>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.NotFound);
        EstablishmentApi.Setup(api => api.GetLocalAuthorityStatisticalNeighbours(It.IsAny<string>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.NotFound);

        LocalAuthorityApi.Reset();
        LocalAuthorityApi.Setup(api => api.SingleAsync(It.IsAny<string>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.NotFound());

        return this;
    }

    public BenchmarkingWebAppClient SetupEstablishmentWithException()
    {
        EstablishmentApi.Reset();
        EstablishmentApi.Setup(api => api.GetSchool(It.IsAny<string>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        EstablishmentApi.Setup(api => api.GetTrust(It.IsAny<string>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        EstablishmentApi.Setup(api => api.GetLocalAuthority(It.IsAny<string>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        EstablishmentApi.Setup(api => api.GetLocalAuthorityStatisticalNeighbours(It.IsAny<string>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        EstablishmentApi.Setup(api => api.GetLocalAuthorities(It.IsAny<CancellationToken>())).Throws(new Exception());
        EstablishmentApi.Setup(api => api.SuggestSchools(It.IsAny<string>(), It.IsAny<string[]?>(), It.IsAny<bool?>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        EstablishmentApi.Setup(api => api.SuggestTrusts(It.IsAny<string>(), It.IsAny<string[]?>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        EstablishmentApi.Setup(api => api.SuggestLocalAuthorities(It.IsAny<string>(), It.IsAny<string[]?>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        EstablishmentApi.Setup(api => api.SearchSchools(It.IsAny<SearchRequest>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        EstablishmentApi.Setup(api => api.SearchTrusts(It.IsAny<SearchRequest>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        EstablishmentApi.Setup(api => api.SearchLocalAuthorities(It.IsAny<SearchRequest>(), It.IsAny<CancellationToken>())).Throws(new Exception());

        LocalAuthorityApi.Reset();
        LocalAuthorityApi.Setup(api => api.SingleAsync(It.IsAny<string>(), It.IsAny<CancellationToken>())).Throws(new Exception());

        return this;
    }

    public BenchmarkingWebAppClient SetupEstablishmentWithTaskCanceledException()
    {
        EstablishmentApi.Reset();
        EstablishmentApi
            .Setup(api => api.SuggestSchools(It.IsAny<string>(), It.IsAny<string[]?>(), It.IsAny<bool?>(), It.IsAny<CancellationToken>()))
            .Throws(new TaskCanceledException());
        return this;
    }

    public BenchmarkingWebAppClient SetupEstablishment(SearchResponse<SchoolSummary> schools)
    {
        EstablishmentApi.Reset();
        EstablishmentApi.Setup(api => api.SearchSchools(It.IsAny<SearchRequest>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(schools));
        return this;
    }

    public BenchmarkingWebAppClient SetupEstablishment(SearchResponse<TrustSummary> trusts)
    {
        EstablishmentApi.Reset();
        EstablishmentApi.Setup(api => api.SearchTrusts(It.IsAny<SearchRequest>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(trusts));
        return this;
    }

    public BenchmarkingWebAppClient SetupEstablishment(SearchResponse<LocalAuthoritySummary> localAuthorities)
    {
        EstablishmentApi.Reset();
        EstablishmentApi.Setup(api => api.SearchLocalAuthorities(It.IsAny<SearchRequest>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(localAuthorities));
        return this;
    }

    public BenchmarkingWebAppClient SetupCensus(
        School? school = null,
        Census? census = null,
        Census[]? censuses = null,
        CensusHistoryRows? historySchool = null,
        CensusHistoryRows? historyComparatorSet = null,
        CensusHistoryRows? historyNational = null)
    {
        CensusApi.Reset();

        if (school?.URN != null)
        {
            CensusApi
                .Setup(api => api.Get(school.URN, It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>()))
                .ReturnsAsync(ApiResult.Ok(census));

            CensusApi
                .Setup(api => api.SchoolHistory(school.URN, It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>()))
                .ReturnsAsync(ApiResult.Ok(historySchool));

            CensusApi
                .Setup(api => api.SchoolHistoryComparatorSetAverage(school.URN, It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>()))
                .ReturnsAsync(ApiResult.Ok(historyComparatorSet));
        }

        CensusApi
            .Setup(api => api.Query(It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>()))
            .ReturnsAsync(ApiResult.Ok(censuses ?? []));

        CensusApi
            .Setup(api => api.SchoolHistoryNationalAverage(It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>()))
            .ReturnsAsync(ApiResult.Ok(historyNational));

        return this;
    }

    public BenchmarkingWebAppClient SetupCensusWithException()
    {
        CensusApi.Reset();
        CensusApi
            .Setup(api => api.SchoolHistory(It.IsAny<string>(), It.IsAny<ApiQuery>(), It.IsAny<CancellationToken>()))
            .Throws(new Exception());
        CensusApi.Setup(api => api.Query(It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        return this;
    }

    // public BenchmarkingWebAppClient SetupInsights(School school,SchoolBalance? balance = null, SchoolExpenditure? expenditure = null, SchoolCharacteristic? characteristic = null)
    // {
    //     InsightApi.Reset();
    //     MetricRagRatingApi.Reset();
    //     CustomDataApi.Reset();
    //     ExpenditureApi.Reset();
    //     BalanceApi.Reset();
    //     SchoolInsightApi.Reset();
    //
    //
    //     CustomDataApi.Setup(api => api.UpsertSchoolAsync(It.IsAny<string>(), It.IsAny<PutCustomDataRequest>()))
    //         .ReturnsAsync(ApiResult.Ok);
    //
    //     BalanceApi.Setup(api => api.School(school.URN, It.IsAny<ApiQuery?>())).ReturnsAsync();
    //     ExpenditureApi.Setup(api => api.School(school.URN, It.IsAny<ApiQuery?>())).ReturnsAsync(ApiResult.Ok(expenditure));
    //     ExpenditureApi.Setup(api => api.QuerySchools(It.IsAny<ApiQuery?>())).ReturnsAsync(ApiResult.Ok());
    //     InsightApi.Setup(api => api.GetCurrentReturnYears())
    //         .ReturnsAsync(ApiResult.Ok(new FinanceYears
    //         {
    //             Aar = 2022,
    //             Cfr = 2021
    //         }));
    //     MetricRagRatingApi.Setup(api => api.GetDefaultAsync(It.IsAny<ApiQuery?>()))
    //         .ReturnsAsync(ApiResult.Ok(Array.Empty<RagRating>()));
    //     ExpenditureApi.Setup(api => api.School(school.URN, It.IsAny<ApiQuery?>()))
    //         .ReturnsAsync(ApiResult.Ok(expenditure));
    //     SchoolInsightApi.Setup(api => api.GetCharacteristicsAsync(school.URN ?? "")).ReturnsAsync(ApiResult.Ok(characteristic));
    //     return this;
    // }

    public BenchmarkingWebAppClient SetupIncome(School school, SchoolIncome? income = null)
    {
        IncomeApi.Reset();
        IncomeApi.Setup(api => api.School(school.URN, It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>()))
            .ReturnsAsync(ApiResult.Ok(income));
        return this;
    }

    public BenchmarkingWebAppClient SetupBalance(School school, SchoolBalance? balance = null)
    {
        BalanceApi.Reset();
        BalanceApi.Setup(api => api.School(school.URN, It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(balance ?? new SchoolBalance()));
        return this;
    }

    public BenchmarkingWebAppClient SetupBalance(Trust trust, TrustBalance? balance = null)
    {
        BalanceApi.Reset();
        BalanceApi.Setup(api => api.Trust(trust.CompanyNumber, It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(balance ?? new TrustBalance()));
        return this;
    }

    public BenchmarkingWebAppClient SetupBudgetForecast(
        Trust trust,
        BudgetForecastReturn[]? returns = null,
        BudgetForecastReturnMetric[]? metrics = null,
        int? currentYear = null)
    {
        BudgetForecastApi.Reset();
        BudgetForecastApi.Setup(api => api.BudgetForecastReturns(trust.CompanyNumber, It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(returns ?? []));
        BudgetForecastApi.Setup(api => api.BudgetForecastReturnsMetrics(trust.CompanyNumber, It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(metrics ?? []));
        BudgetForecastApi.Setup(api => api.GetCurrentBudgetForecastYear(trust.CompanyNumber, It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(currentYear ?? 2022));
        return this;
    }

    public BenchmarkingWebAppClient SetupInsights()
    {
        YearsApi.Reset();

        YearsApi.Setup(api => api.GetCurrentReturnYears()).ReturnsAsync(ApiResult.Ok(new FinanceYears
        {
            Aar = 2022,
            Cfr = 2021,
            S251 = 2024,
            Ks4Progress = 2024
        }));

        return this;
    }

    public BenchmarkingWebAppClient SetupBalance(SchoolBalance? balance = null)
    {
        BalanceApi.Reset();

        BalanceApi.Setup(api => api.School(It.IsAny<string?>(), It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(balance ?? new SchoolBalance
        {
            PeriodCoveredByReturn = 12
        }));

        return this;
    }

    public BenchmarkingWebAppClient SetupMetricRagRating(IEnumerable<RagRating>? ratings = null, IEnumerable<RagRating>? userDefinedRating = null)
    {
        MetricRagRatingApi.Reset();

        MetricRagRatingApi.Setup(api => api.GetDefaultAsync(It.IsAny<ApiQuery?>())).ReturnsAsync(ApiResult.Ok(ratings ?? []));
        MetricRagRatingApi.Setup(api => api.UserDefinedAsync(It.IsAny<string>())).ReturnsAsync(ApiResult.Ok(userDefinedRating ?? []));

        return this;
    }

    public BenchmarkingWebAppClient SetupMetricRagRatingIncCustom(string customData, IEnumerable<RagRating> customRatings, IEnumerable<RagRating>? originalRatings = null)
    {
        MetricRagRatingApi.Reset();

        MetricRagRatingApi.Setup(api => api.GetDefaultAsync(It.IsAny<ApiQuery?>())).ReturnsAsync(ApiResult.Ok(originalRatings ?? []));
        MetricRagRatingApi.Setup(api => api.CustomAsync(customData)).ReturnsAsync(ApiResult.Ok(customRatings));

        return this;
    }

    public BenchmarkingWebAppClient SetupMetricRagRatingSummary(IEnumerable<RagRatingSummary>? ratings = null)
    {
        MetricRagRatingApi.Reset();
        MetricRagRatingApi.Setup(api => api.SummaryAsync(It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(ratings ?? []));

        return this;
    }

    public BenchmarkingWebAppClient SetupExpenditure(
        School school,
        SchoolExpenditure? expenditure = null,
        SchoolExpenditure[]? expenditures = null,
        SchoolExpenditure? customDataExpenditure = null,
        string? customDataIdentifier = null
        )
    {
        ExpenditureApi.Reset();
        ExpenditureApi
            .Setup(api => api.School(school.URN, It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>()))
            .ReturnsAsync(ApiResult.Ok(expenditure ?? new SchoolExpenditure
            {
                PeriodCoveredByReturn = 12
            }));
        ExpenditureApi
            .Setup(api => api.QuerySchools(It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>()))
            .ReturnsAsync(ApiResult.Ok(expenditures ?? []));
        if (customDataIdentifier != null)
        {
            ExpenditureApi
                .Setup(api => api.SchoolCustom(school.URN, customDataIdentifier, It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>()))
                .ReturnsAsync(ApiResult.Ok(customDataExpenditure));
        }
        return this;
    }

    public BenchmarkingWebAppClient SetupExpenditureForTrusts(TrustExpenditure[] expenditure)
    {
        ExpenditureApi.Reset();
        ExpenditureApi
            .Setup(api => api.QueryTrusts(It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>()))
            .ReturnsAsync(ApiResult.Ok(expenditure));
        return this;
    }

    public BenchmarkingWebAppClient SetupExpenditure(School school, ExpenditureHistoryRows historySchool, ExpenditureHistoryRows? historyComparatorSet = null, ExpenditureHistoryRows? historyNational = null)
    {
        ExpenditureApi.Reset();
        ExpenditureApi
            .Setup(api => api.SchoolHistory(school.URN, It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>()))
            .ReturnsAsync(ApiResult.Ok(historySchool));
        ExpenditureApi
            .Setup(api => api.SchoolHistoryComparatorSetAverage(school.URN, It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>()))
            .ReturnsAsync(ApiResult.Ok(historyComparatorSet));
        ExpenditureApi
            .Setup(api => api.SchoolHistoryNationalAverage(It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>()))
            .ReturnsAsync(ApiResult.Ok(historyNational));
        return this;
    }

    public BenchmarkingWebAppClient SetupExpenditureWithException()
    {
        ExpenditureApi.Reset();
        ExpenditureApi
            .Setup(api => api.SchoolHistory(It.IsAny<string>(), It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        ExpenditureApi
            .Setup(api => api.SchoolHistoryComparatorSetAverage(It.IsAny<string>(), It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        ExpenditureApi
            .Setup(api => api.SchoolHistoryNationalAverage(It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        ExpenditureApi
            .Setup(api => api.School(It.IsAny<string>(), It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        ExpenditureApi
            .Setup(api => api.QuerySchools(It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        ExpenditureApi
            .Setup(api => api.SchoolCustom(It.IsAny<string>(), It.IsAny<string>(), It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        return this;
    }

    public BenchmarkingWebAppClient SetupSchoolInsight(School school, SchoolCharacteristic? characteristic = null)
    {
        SchoolInsightApi.Reset();
        SchoolInsightApi
            .Setup(api => api.GetCharacteristicsAsync(school.URN ?? "", It.IsAny<CancellationToken>()))
            .ReturnsAsync(ApiResult.Ok(characteristic ?? new SchoolCharacteristic()));
        return this;
    }

    public BenchmarkingWebAppClient SetUpCustomData(CustomDataSchool? customData = null)
    {
        CustomDataApi.Reset();
        CustomDataApi.Setup(api => api.UpsertSchoolAsync(It.IsAny<string>(), It.IsAny<PostCustomDataRequest>())).ReturnsAsync(ApiResult.Ok());
        CustomDataApi.Setup(api => api.GetSchoolAsync(It.IsAny<string>(), It.IsAny<string>())).ReturnsAsync(ApiResult.Ok(customData));
        CustomDataApi.Setup(api => api.RemoveSchoolAsync(It.IsAny<string>(), It.IsAny<string>())).ReturnsAsync(ApiResult.Ok());
        return this;
    }

    public BenchmarkingWebAppClient SetupSchoolInsight(params SchoolCharacteristic[] characteristics)
    {
        SchoolInsightApi.Reset();
        SchoolInsightApi.Setup(api => api.GetCharacteristicsAsync(It.IsAny<string>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(characteristics.FirstOrDefault()));
        SchoolInsightApi.Setup(api => api.GetCharacteristicsAsync(It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(characteristics));
        return this;
    }

    public BenchmarkingWebAppClient SetupTrustInsightApi(IEnumerable<TrustCharacteristic>? characteristics = null)
    {
        TrustInsightApi.Reset();
        TrustInsightApi.Setup(api => api.GetCharacteristicsAsync(It.IsAny<ApiQuery?>())).ReturnsAsync(ApiResult.Ok(characteristics ?? []));
        return this;
    }

    public BenchmarkingWebAppClient SetupComparatorApi(ComparatorSchools? comparatorSchools = null, ComparatorTrusts? comparatorTrusts = null)
    {
        ComparatorApi.Reset();
        ComparatorApi.Setup(api => api.CreateSchoolsAsync(It.IsAny<string>(), It.IsAny<PostSchoolComparatorsRequest>())).ReturnsAsync(ApiResult.Ok(comparatorSchools));
        ComparatorApi.Setup(api => api.CreateTrustsAsync(It.IsAny<string>(), It.IsAny<PostTrustComparatorsRequest>())).ReturnsAsync(ApiResult.Ok(comparatorTrusts));
        return this;
    }

    public BenchmarkingWebAppClient SetupComparatorSetApi()
    {
        ComparatorApi.Reset();
        ComparatorSetApi.Setup(api => api.UpsertUserDefinedSchoolAsync(It.IsAny<string>(), It.IsAny<PostComparatorSetUserDefinedRequest>())).ReturnsAsync(ApiResult.Ok());
        ComparatorSetApi.Setup(api => api.UpsertUserDefinedTrustAsync(It.IsAny<string>(), It.IsAny<PostComparatorSetUserDefinedRequest>())).ReturnsAsync(ApiResult.Ok());
        ComparatorSetApi.Setup(api => api.RemoveUserDefinedSchoolAsync(It.IsAny<string>(), It.IsAny<string>())).ReturnsAsync(ApiResult.Ok());
        ComparatorSetApi.Setup(api => api.RemoveUserDefinedTrustAsync(It.IsAny<string>(), It.IsAny<string>())).ReturnsAsync(ApiResult.Ok());
        return this;
    }

    public BenchmarkingWebAppClient SetupComparatorSetApi(UserDefinedTrustComparatorSet trustComparatorSet)
    {
        ComparatorApi.Reset();
        ComparatorSetApi.Setup(api => api.GetUserDefinedTrustAsync(It.IsAny<string>(), It.IsAny<string>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(trustComparatorSet));
        return this;
    }

    public BenchmarkingWebAppClient SetupComparatorSetApiWithException()
    {
        ComparatorSetApi.Reset();
        ComparatorSetApi.Setup(api => api.GetDefaultSchoolAsync(It.IsAny<string>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        return this;
    }

    public BenchmarkingWebAppClient SetupComparatorSetApiWithTaskCanceledException()
    {
        ComparatorSetApi.Reset();
        ComparatorSetApi.Setup(api => api.GetDefaultSchoolAsync(It.IsAny<string>(), It.IsAny<CancellationToken>())).Throws(new TaskCanceledException());
        return this;
    }

    public BenchmarkingWebAppClient SetupComparatorSet(School school, SchoolComparatorSet? comparatorSet)
    {
        ComparatorSetApi.Reset();
        ComparatorSetApi.Setup(api => api.GetDefaultSchoolAsync(school.URN!, It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(comparatorSet));
        return this;
    }

    public BenchmarkingWebAppClient SetupComparatorSet(School school, UserDefinedSchoolComparatorSet? userDefinedComparatorSet)
    {
        ComparatorSetApi.Reset();
        ComparatorSetApi.Setup(api => api.GetUserDefinedSchoolAsync(school.URN!, It.IsAny<string>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(userDefinedComparatorSet));
        return this;
    }

    public BenchmarkingWebAppClient SetupCustomComparatorSet(School school, SchoolComparatorSet comparatorSet, UserDefinedSchoolComparatorSet? userDefinedComparatorSet)
    {
        ComparatorSetApi.Reset();
        ComparatorSetApi.Setup(api => api.GetCustomSchoolAsync(school.URN!, It.IsAny<string>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(comparatorSet));
        ComparatorSetApi.Setup(api => api.GetUserDefinedSchoolAsync(school.URN!, It.IsAny<string>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(userDefinedComparatorSet));
        return this;
    }

    public BenchmarkingWebAppClient SetupComparatorSet(Trust trust, UserDefinedSchoolComparatorSet? comparatorSet)
    {
        ComparatorSetApi.Reset();
        ComparatorSetApi.Setup(api => api.GetUserDefinedTrustAsync(trust.CompanyNumber!, It.IsAny<string>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(comparatorSet));
        return this;
    }

    // public BenchmarkingWebAppClient SetupBenchmarkWithNotFound()
    // {
    //     FinancialPlanApi.Reset();
    //     FinancialPlanApi.Setup(api => api.GetAsync(It.IsAny<string>(), It.IsAny<int>()))
    //         .ReturnsAsync(ApiResult.NotFound());
    //     return this;
    // }


    public BenchmarkingWebAppClient SetupFinancialPlan(FinancialPlanInput? plan = null)
    {
        FinancialPlanApi.Reset();

        if (plan == null)
        {
            FinancialPlanApi.Setup(api => api.GetAsync(It.IsAny<string>(), It.IsAny<int>()))
                .ReturnsAsync(ApiResult.NotFound());
        }
        else
        {
            ArgumentNullException.ThrowIfNull(plan.Urn);
            FinancialPlanApi.Setup(api => api.GetAsync(plan.Urn, plan.Year)).ReturnsAsync(ApiResult.Ok(plan));
        }

        FinancialPlanApi
            .Setup(api => api.QueryAsync(It.IsAny<ApiQuery?>()))
            .ReturnsAsync(ApiResult.Ok(Array.Empty<FinancialPlanInput>()));

        FinancialPlanApi
            .Setup(api => api.UpsertAsync(It.IsAny<PutFinancialPlanRequest>()))
            .ReturnsAsync(ApiResult.Ok())
            .Callback<PutFinancialPlanRequest>(request =>
                FinancialPlanApi.Setup(api => api.GetAsync(request.Urn ?? "", request.Year))
                    .ReturnsAsync(ApiResult.Ok(new FinancialPlanInput
                    {
                        Urn = request.Urn,
                        Year = request.Year.GetValueOrDefault(),
                        UseFigures = request.UseFigures,
                        EducationSupportStaffCosts = request.EducationSupportStaffCosts.ToString(),
                        TotalIncome = request.TotalIncome.ToString(),
                        TotalExpenditure = request.TotalExpenditure.ToString(),
                        TotalTeacherCosts = request.TotalTeacherCosts.ToString(),
                        TotalNumberOfTeachersFte = request.TotalNumberOfTeachersFte,
                        HasMixedAgeClasses = request.HasMixedAgeClasses,
                        MixedAgeReceptionYear1 = request.MixedAgeReceptionYear1,
                        MixedAgeYear1Year2 = request.MixedAgeYear1Year2,
                        MixedAgeYear2Year3 = request.MixedAgeYear2Year3,
                        MixedAgeYear3Year4 = request.MixedAgeYear3Year4,
                        MixedAgeYear4Year5 = request.MixedAgeYear4Year5,
                        MixedAgeYear5Year6 = request.MixedAgeYear5Year6,
                        TimetablePeriods = request.TimetablePeriods.ToString()
                    })));
        return this;
    }

    public BenchmarkingWebAppClient SetupUserData(UserData[]? data = null)
    {
        UserDataApi.Reset();
        UserDataApi.Setup(api => api.GetAsync(It.IsAny<ApiQuery>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(data ?? []));
        return this;
    }

    public BenchmarkingWebAppClient SetupLocalAuthoritiesWithException()
    {
        LocalAuthoritiesApi.Reset();
        LocalAuthoritiesApi.Setup(api => api.GetHighNeeds(It.IsAny<ApiQuery>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        LocalAuthoritiesApi.Setup(api => api.GetHighNeedsHistory(It.IsAny<ApiQuery>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        LocalAuthoritiesApi.Setup(api => api.GetSchoolsFinance(It.IsAny<string>(), It.IsAny<ApiQuery>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        LocalAuthoritiesApi.Setup(api => api.GetSchoolsWorkforce(It.IsAny<string>(), It.IsAny<ApiQuery>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        return this;
    }

    public BenchmarkingWebAppClient SetupHighNeeds(LocalAuthorityHighNeeds<HighNeeds>[]? highNeeds, HighNeedsHistory<HighNeedsYear>? history)
    {
        LocalAuthoritiesApi.Reset();
        LocalAuthoritiesApi.Setup(api => api.GetHighNeeds(It.IsAny<ApiQuery>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(highNeeds ?? []));
        LocalAuthoritiesApi.Setup(api => api.GetHighNeedsHistory(It.IsAny<ApiQuery>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(history));
        return this;
    }

    public BenchmarkingWebAppClient SetupLocalAuthoritySchools(LocalAuthoritySchoolFinancial[]? schoolFinancials, LocalAuthoritySchoolWorkforce[]? schoolWorkforces = null)
    {
        LocalAuthoritiesApi.Reset();
        LocalAuthoritiesApi.Setup(api => api.GetSchoolsFinance(It.IsAny<string>(), It.IsAny<ApiQuery>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(schoolFinancials ?? []));
        LocalAuthoritiesApi.Setup(api => api.GetSchoolsWorkforce(It.IsAny<string>(), It.IsAny<ApiQuery>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(schoolWorkforces ?? []));
        return this;
    }

    public BenchmarkingWebAppClient SetupEducationHealthCarePlans(LocalAuthorityNumberOfPlans[]? plans, EducationHealthCarePlansHistory<LocalAuthorityNumberOfPlansYear>? history)
    {
        EducationHealthCarePlansApi.Reset();
        EducationHealthCarePlansApi.Setup(api => api.GetEducationHealthCarePlans(It.IsAny<ApiQuery>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(plans ?? []));
        EducationHealthCarePlansApi.Setup(api => api.GetEducationHealthCarePlansHistory(It.IsAny<ApiQuery>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(history));
        return this;
    }

    public BenchmarkingWebAppClient SetupEducationHealthCarePlansWithException()
    {
        EducationHealthCarePlansApi.Reset();
        EducationHealthCarePlansApi.Setup(api => api.GetEducationHealthCarePlans(It.IsAny<ApiQuery>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        EducationHealthCarePlansApi.Setup(api => api.GetEducationHealthCarePlansHistory(It.IsAny<ApiQuery>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        return this;
    }

    public BenchmarkingWebAppClient SetupLocalAuthoritiesComparators(string code, string[] set)
    {
        LocalAuthorityComparatorSetService.Reset();
        LocalAuthorityComparatorSetService.Setup(s => s.ReadUserDefinedComparatorSetFromSession(code)).Returns(new UserDefinedLocalAuthorityComparatorSet
        {
            Set = set
        });
        return this;
    }

    public BenchmarkingWebAppClient SetupChartRendering<T>(ChartResponse chartResponse)
    {
        ChartResponse[] chartResponses = [];

        ChartRenderingApi.Reset();

        // HorizontalBarCharts
        ChartRenderingApi
            .Setup(api => api.PostHorizontalBarCharts(It.IsAny<PostHorizontalBarChartsRequest<T>>(), It.IsAny<CancellationToken>()))
            .Callback<PostHorizontalBarChartsRequest<T>, CancellationToken>((request, _) =>
            {
                // cross-reference POST-ed Id with response Id
                chartResponses = request
                    .Select(r => new ChartResponse
                    {
                        Id = r.Id,
                        Html = chartResponse.Html
                    })
                    .ToArray();
            })
            .ReturnsAsync(() => ApiResult.Ok(chartResponses));
        ChartRenderingApi.Setup(api => api.PostHorizontalBarChart(It.IsAny<PostHorizontalBarChartRequest<T>>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(chartResponse));

        //VerticalBarCharts
        ChartRenderingApi
            .Setup(api => api.PostVerticalBarCharts(It.IsAny<PostVerticalBarChartsRequest<T>>(), It.IsAny<CancellationToken>()))
            .Callback<PostVerticalBarChartsRequest<T>, CancellationToken>((request, _) =>
            {
                // cross-reference POST-ed Id with response Id
                chartResponses = request
                    .Select(r => new ChartResponse
                    {
                        Id = r.Id,
                        Html = chartResponse.Html
                    })
                    .ToArray();
            })
            .ReturnsAsync(() => ApiResult.Ok(chartResponses));
        ChartRenderingApi.Setup(api => api.PostVerticalBarChart(It.IsAny<PostVerticalBarChartRequest<T>>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(chartResponse));

        // LineCharts
        ChartRenderingApi
            .Setup(api => api.PostLineCharts(It.IsAny<PostLineChartsRequest<T>>(), It.IsAny<CancellationToken>()))
            .Callback<PostLineChartsRequest<T>, CancellationToken>((request, _) =>
            {
                // cross-reference POST-ed Id with response Id
                chartResponses = request
                    .Select(r => new ChartResponse
                    {
                        Id = r.Id,
                        Html = chartResponse.Html
                    })
                    .ToArray();
            })
            .ReturnsAsync(() => ApiResult.Ok(chartResponses));
        ChartRenderingApi.Setup(api => api.PostLineChart(It.IsAny<PostLineChartRequest<T>>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(chartResponse));

        return this;
    }

    public BenchmarkingWebAppClient SetupSingleChartRendering<T>(string chartSvg)
    {
        ChartRenderingApi.Reset();
        ChartRenderingApi.Setup(api => api.PostHorizontalBarChart(It.IsAny<PostHorizontalBarChartRequest<T>>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(chartSvg));
        return this;
    }

    //TODO: what kind of assertions are needed
    public BenchmarkingWebAppClient SetupCommercialResources(CommercialResourceCategorised[] resources)
    {
        CommercialResourcesApi.Reset();
        CommercialResourcesApi.Setup(api => api.GetCommercialResources()).ReturnsAsync(ApiResult.Ok(resources));
        return this;
    }

    public BenchmarkingWebAppClient SetupBanner(Banner? banner)
    {
        BannerApi.Reset();
        BannerApi.Setup(api => api.GetBanner(It.IsAny<string>())).ReturnsAsync(banner == null ? ApiResult.NotFound() : ApiResult.Ok(banner));
        return this;
    }

    public BenchmarkingWebAppClient SetupNews(News[] news)
    {
        NewsApi.Reset();
        NewsApi.Setup(api => api.GetNews(It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(news));
        return this;
    }

    public BenchmarkingWebAppClient SetupNewsArticle(News? news)
    {
        NewsApi.Reset();
        NewsApi.Setup(api => api.GetNewsArticle(It.IsAny<string>(), It.IsAny<CancellationToken>())).ReturnsAsync(news == null ? ApiResult.NotFound() : ApiResult.Ok(news));
        return this;
    }

    public BenchmarkingWebAppClient SetupNewsWithException()
    {
        NewsApi.Reset();
        NewsApi.Setup(api => api.GetNews(It.IsAny<CancellationToken>())).Throws(new Exception());
        NewsApi.Setup(api => api.GetNewsArticle(It.IsAny<string>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        return this;
    }

    public BenchmarkingWebAppClient SetupChartRenderingWithException<T>()
    {
        ChartRenderingApi.Reset();
        ChartRenderingApi.Setup(api => api.PostHorizontalBarChart(It.IsAny<PostHorizontalBarChartRequest<T>>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        ChartRenderingApi.Setup(api => api.PostHorizontalBarCharts(It.IsAny<PostHorizontalBarChartsRequest<T>>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        ChartRenderingApi.Setup(api => api.PostVerticalBarChart(It.IsAny<PostVerticalBarChartRequest<T>>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        ChartRenderingApi.Setup(api => api.PostVerticalBarCharts(It.IsAny<PostVerticalBarChartsRequest<T>>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        ChartRenderingApi.Setup(api => api.PostLineChart(It.IsAny<PostLineChartRequest<T>>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        ChartRenderingApi.Setup(api => api.PostLineCharts(It.IsAny<PostLineChartsRequest<T>>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        return this;
    }

    public BenchmarkingWebAppClient SetupItSpend(SchoolItSpend[]? schoolSpend = null, TrustItSpend[]? trustSpend = null, TrustItSpendForecastYear[]? trustForecast = null)
    {
        ItSpendApi.Reset();
        ItSpendApi.Setup(api => api.QuerySchools(It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(schoolSpend ?? []));
        ItSpendApi.Setup(api => api.QueryTrusts(It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(trustSpend ?? []));
        ItSpendApi.Setup(api => api.TrustForecast(It.IsAny<string>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(trustForecast ?? []));
        return this;
    }

    public BenchmarkingWebAppClient SetupItSpendWithException()
    {
        ItSpendApi.Reset();
        ItSpendApi.Setup(api => api.QuerySchools(It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        ItSpendApi.Setup(api => api.QueryTrusts(It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        return this;
    }

    public BenchmarkingWebAppClient SetupHttpContextAccessor(ConcurrentDictionary<string, byte[]>? items = null, string? path = null, string? query = null)
    {
        HttpContextAccessor.Reset();
        var session = new SessionStub(items);
        var context = new DefaultHttpContext
        {
            Session = session
        };

        if (!string.IsNullOrWhiteSpace(path))
        {
            context.Request.Path = path;
        }

        if (!string.IsNullOrWhiteSpace(query))
        {
            context.Request.QueryString = QueryString.FromUriComponent(query);
        }

        HttpContextAccessor.Setup(a => a.HttpContext).Returns(context);
        return this;
    }

    public BenchmarkingWebAppClient SetupSchool(
        School school,
        SeniorLeadershipGroup[]? group = null,
        IncomeHistoryRows? incomeHistorySchool = null,
        IncomeHistoryRows? incomeHistoryComparatorSet = null,
        IncomeHistoryRows? incomeHistoryNational = null,
        BalanceHistoryRows? balanceHistorySchool = null,
        BalanceHistoryRows? balanceHistoryComparatorSet = null,
        BalanceHistoryRows? balanceHistoryNational = null,
        LocalAuthorityRiskIndicatorsHistoryRows? riskIndicatorsHistory = null,
        LocalAuthorityRiskIndicators? riskIndicators = null,
        RisksMetrics[]? riskMetrics = null,
        SchoolCharacteristic[]? characteristics = null
        )
    {
        SchoolApi.Reset();
        SchoolApi.Setup(api => api.SingleAsync(It.IsAny<string>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(school));
        SchoolApi.Setup(api => api.QuerySeniorLeadershipAsync(It.IsAny<ApiQuery>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(group ?? []));
        SchoolApi.Setup(api => api.QueryIncomeHistoryAsync(It.IsAny<string>(), It.IsAny<ApiQuery>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(incomeHistorySchool));
        SchoolApi.Setup(api => api.QueryIncomeComparatorSetAverageHistoryAsync(It.IsAny<string>(), It.IsAny<ApiQuery>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(incomeHistoryComparatorSet));
        SchoolApi.Setup(api => api.QueryIncomeNationalAverageHistoryAsync(It.IsAny<ApiQuery>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(incomeHistoryNational));
        SchoolApi.Setup(api => api.QueryBalanceHistoryAsync(It.IsAny<string>(), It.IsAny<ApiQuery>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(balanceHistorySchool));
        SchoolApi.Setup(api => api.QueryBalanceComparatorSetAverageHistoryAsync(It.IsAny<string>(), It.IsAny<ApiQuery>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(balanceHistoryComparatorSet));
        SchoolApi.Setup(api => api.QueryBalanceNationalAverageHistoryAsync(It.IsAny<ApiQuery>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(balanceHistoryNational));
        SchoolApi.Setup(api => api.RisksHistoryAsync(It.IsAny<string>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(riskIndicatorsHistory));
        SchoolApi.Setup(api => api.RisksAsync(It.IsAny<string>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(riskIndicators));
        SchoolApi.Setup(api => api.RisksMetricsAsync(It.IsAny<string>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(riskMetrics));
        SchoolApi.Setup(api => api.QueryAsync(It.IsAny<ApiQuery>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(characteristics ?? []));
        return this;
    }

    public BenchmarkingWebAppClient SetupSchoolWithNotFound()
    {
        SchoolApi.Reset();
        SchoolApi.Setup(api => api.SingleAsync(It.IsAny<string>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.NotFound);
        return this;
    }

    public BenchmarkingWebAppClient SetupSchoolWithException()
    {
        SchoolApi.Reset();
        SchoolApi.Setup(api => api.SingleAsync(It.IsAny<string>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        return this;
    }

    public BenchmarkingWebAppClient SetupLocalAuthorityEndpoints(
        Web.App.Domain.LocalAuthorities.LocalAuthority localAuthority,
        EducationHealthCarePlans[]? educationHealthCarePlans = null,
        HighNeedsSpending[]? highNeedsSpendings = null,
        PagedResults<LocalAuthorityRiskIndicators>? risksResults = null)
    {
        LocalAuthorityApi.Reset();
        LocalAuthorityApi.Setup(api => api.SingleAsync(It.IsAny<string>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(localAuthority));
        LocalAuthorityApi.Setup(api => api.QueryEhcpAsync(It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(educationHealthCarePlans ?? []));
        LocalAuthorityApi.Setup(api => api.QueryHighNeedsV2Async(It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(highNeedsSpendings ?? []));
        LocalAuthorityApi.Setup(api => api.QueryRisksAsync(It.IsAny<ApiQuery?>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.Ok(risksResults ?? new PagedResults<LocalAuthorityRiskIndicators>()));
        return this;
    }

    public BenchmarkingWebAppClient SetupLocalAuthorityEndpointsWithNotFound()
    {
        LocalAuthorityApi.Reset();
        LocalAuthorityApi.Setup(api => api.SingleAsync(It.IsAny<string>(), It.IsAny<CancellationToken>())).ReturnsAsync(ApiResult.NotFound);
        return this;
    }

    public BenchmarkingWebAppClient SetupLocalAuthorityEndpointsWithException()
    {
        LocalAuthorityApi.Reset();
        LocalAuthorityApi.Setup(api => api.SingleAsync(It.IsAny<string>(), It.IsAny<CancellationToken>())).Throws(new Exception());
        return this;
    }

    private class SessionStub(ConcurrentDictionary<string, byte[]>? items = null) : ISession
    {
        private readonly ConcurrentDictionary<string, byte[]> _items = items ?? new ConcurrentDictionary<string, byte[]>();

        public Task LoadAsync(CancellationToken cancellationToken = new()) => throw new NotImplementedException();

        public Task CommitAsync(CancellationToken cancellationToken = new()) => throw new NotImplementedException();

        public bool TryGetValue(string key, [MaybeNullWhen(false)] out byte[] value) => _items.TryGetValue(key, out value);

        public void Set(string key, byte[] value)
        {
            _items[key] = value;
        }

        public void Remove(string key)
        {
            _items.Remove(key, out _);
        }

        public void Clear()
        {
            _items.Clear();
        }

        public bool IsAvailable => true;

        public string Id => nameof(SessionStub);

        public IEnumerable<string> Keys => _items.Keys;
    }
}
