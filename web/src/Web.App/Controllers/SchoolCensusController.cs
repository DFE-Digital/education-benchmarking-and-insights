using Microsoft.AspNetCore.Http.Extensions;
using Microsoft.AspNetCore.Mvc;
using Microsoft.FeatureManagement;
using Microsoft.FeatureManagement.Mvc;
using Web.App.ActionResults;
using Web.App.Attributes;
using Web.App.Attributes.RequestTelemetry;
using Web.App.Domain;
using Web.App.Domain.Charts;
using Web.App.Domain.Schools;
using Web.App.Infrastructure.Apis;
using Web.App.Infrastructure.Apis.Benchmark;
using Web.App.Infrastructure.Apis.Insight;
using Web.App.Infrastructure.Extensions;
using Web.App.Services;
using Web.App.ViewModels;
// ReSharper disable UnusedAutoPropertyAccessor.Local
// ReSharper disable InvertIf

namespace Web.App.Controllers;

[Controller]
[Route("school/{urn}/census")]
[ValidateUrn]
public class SchoolCensusController(
    ICensusApi censusApi,
    IComparatorSetApi comparatorSetApi,
    IChartRenderingApi chartRenderingApi,
    ISchoolApi schoolApi,
    ILogger<SchoolCensusController> logger,
    IUserDataService userDataService,
    ISchoolComparatorSetService schoolComparatorSetService,
    IProgressBandingsService progressBandingsService,
    ISchoolCensusService schoolCensusService,
    ISchoolPerformanceDataService performanceDataService,
    IFeatureManager featureManager)
    : Controller
{
    [HttpGet]
    [SchoolRequestTelemetry(TrackedRequestFeature.BenchmarkWorkforce)]
    public async Task<IActionResult> Index(
        string urn,
        bool displayAttainment8 = false,
        CensusDimensions.BandingsAsOptions[]? bandingsAs = null,
        Views.ViewAsOptions viewAs = Views.ViewAsOptions.Chart,
        Dictionary<SchoolCensusCategories.Category, CensusDimensions.ResultAsOptions>? resultsAs = null)
    {
        using (logger.BeginScope(new { urn }))
        {
            try
            {
                ViewData[ViewDataKeys.BreadcrumbNode] = BreadcrumbNodes.SchoolCensus(urn);

                var school = await School(urn);
                var census = await Census(urn);
                var userData = await UserData(urn);
                var defaultComparatorSet = await comparatorSetApi.GetDefaultSchoolAsync(urn).GetResultOrDefault<SchoolComparatorSet>();

                var showSsrCharts = await featureManager.IsEnabledAsync(FeatureFlags.SchoolCensusSsrCharts);

                string[]? customComparatorSet = null;
                if (userData.ComparatorSet != null)
                {
                    var userDefinedSet = await comparatorSetApi.GetUserDefinedSchoolAsync(urn, userData.ComparatorSet)
                        .GetResultOrDefault<UserDefinedSchoolComparatorSet>();
                    customComparatorSet = userDefinedSet?.Set;
                }

                var comparatorUrns = customComparatorSet ?? defaultComparatorSet?.Pupil ?? [];
                var resolvedBandingsAs = bandingsAs ?? [];

                var perf = await performanceDataService.GetPerformanceDataAsync(urn, null, comparatorUrns);
                var effectiveDisplayAttainment8 = perf.ResolveDisplayAttainment8(displayAttainment8);

                List<SchoolCensusCategoryViewModel>? categories = null;
                var resolvedResultsAs = SchoolCensusCategories.All.ToDictionary(
                    c => c,
                    c => c.ResolveResultAs(resultsAs));

                if (showSsrCharts && comparatorUrns.Length > 0)
                {
                    var censusData = await schoolCensusService.GetCensusDataAsync(
                        comparatorUrns,
                        resolvedResultsAs);

                    categories = BuildCategories(censusData, perf);

                    if (viewAs == Views.ViewAsOptions.Chart)
                    {
                        await PopulateChartsAsync(urn, categories, resolvedBandingsAs, effectiveDisplayAttainment8);
                    }
                }

                var seniorLeadershipUrl = await featureManager.IsEnabledAsync(FeatureFlags.SeniorLeadership)
                    ? Url.ActionLink("SeniorLeadership", "SchoolCensus", new { urn })
                    : null;

                var viewModel = new SchoolCensusViewModel(
                    school,
                    userData.ComparatorSet,
                    userData.CustomData,
                    census,
                    defaultComparatorSet,
                    perf.Bandings,
                    categories,
                    perf.ShowAttainment8 ? perf.TopRankedPupil : [])
                {
                    ViewAs = viewAs,
                    ResultsAs = resolvedResultsAs,
                    BandingsAs = resolvedBandingsAs,
                    DisplayAttainment8 = effectiveDisplayAttainment8,
                    SeniorLeadershipUrl = seniorLeadershipUrl
                };

                return View(showSsrCharts ? $"{nameof(Index)}Ssr" : nameof(Index), viewModel);
            }
            catch (Exception e)
            {
                logger.LogError(e, "An error displaying school census: {DisplayUrl}", Request.GetDisplayUrl());
                return e is StatusCodeException s ? StatusCode((int)s.Status) : StatusCode(500);
            }
        }
    }

    [HttpPost]
    public IActionResult Index(
        string urn,
        bool displayAttainment8,
        int viewAs,
        int[]? bandingsAs,
        Dictionary<SchoolCensusCategories.Category, CensusDimensions.ResultAsOptions>? resultsAs,
        string? fragment = null)
    {
        var routeValues = new RouteValueDictionary
        {
            { nameof(urn), urn },
            { nameof(viewAs), viewAs }
        };

        if (displayAttainment8)
        {
            routeValues.Add(nameof(displayAttainment8), true);
        }

        if (bandingsAs is { Length: > 0 })
        {
            routeValues.Add(nameof(bandingsAs), bandingsAs);
        }

        AddResultsAsRouteValues(routeValues, resultsAs);

        var url = Url.Action("Index", routeValues);
        return LocalRedirect($"{url}{(string.IsNullOrWhiteSpace(fragment) ? string.Empty : $"#{Uri.EscapeDataString(fragment)}")}");
    }

    [HttpGet]
    [Route("custom-data")]
    [SchoolAuthorization]
    [SchoolRequestTelemetry(TrackedRequestFeature.CustomisedData)]
    public async Task<IActionResult> CustomData(string urn)
    {
        using (logger.BeginScope(new
        {
            urn
        }))
        {
            try
            {
                var userCustomData = await userDataService.GetCustomDataActiveAsync(User, urn);
                if (userCustomData?.Status != Pipeline.JobStatus.Complete)
                {
                    return RedirectToAction("Index", "School", new
                    {
                        urn
                    });
                }

                ViewData[ViewDataKeys.BreadcrumbNode] = BreadcrumbNodes.SchoolCustomisedDataCensus(urn);

                var school = await School(urn);
                var viewModel = new SchoolCensusViewModel(school, customDataId: userCustomData.Id);

                return View(viewModel);
            }
            catch (Exception e)
            {
                logger.LogError(e, "An error displaying custom school census: {DisplayUrl}", Request.GetDisplayUrl());
                return e is StatusCodeException s ? StatusCode((int)s.Status) : StatusCode(500);
            }
        }
    }

    [HttpGet]
    [Route("senior-leadership")]
    [FeatureGate(FeatureFlags.SeniorLeadership)]
    public async Task<IActionResult> SeniorLeadership(string urn,
        CensusDimensions.ResultAsOptions resultAs = CensusDimensions.ResultAsOptions.Total,
        Views.ViewAsOptions viewAs = Views.ViewAsOptions.Chart)
    {
        using (logger.BeginScope(new
        {
            urn
        }))
        {
            try
            {
                var school = await School(urn);

                var userData = await UserData(urn);
                var defaultComparatorSet = await comparatorSetApi.GetDefaultSchoolAsync(urn).GetResultOrDefault<SchoolComparatorSet>();

                string[]? userDefinedComparatorSet = null;
                if (userData.ComparatorSet != null)
                {
                    var userDefinedSet = await comparatorSetApi.GetUserDefinedSchoolAsync(urn, userData.ComparatorSet)
                        .GetResultOrDefault<UserDefinedSchoolComparatorSet>();
                    userDefinedComparatorSet = userDefinedSet?.Set;
                }

                var group = await GetSeniorLeadershipAsync(userDefinedComparatorSet, defaultComparatorSet?.Pupil, resultAs);

                var chartSvg = string.Empty;
                var chartId = Guid.NewGuid().ToString();

                if (viewAs == Views.ViewAsOptions.Chart)
                {
                    chartSvg = await BuildChart(urn, resultAs, group, chartId);
                }

                var viewModel = new SchoolSeniorLeadershipViewModel(school, group, userData.ComparatorSet, defaultComparatorSet)
                {
                    ViewAs = viewAs,
                    ResultAs = resultAs,
                    ChartSvg = chartSvg,
                    ChartId = chartId
                };

                return View(viewModel);
            }
            catch (Exception e)
            {
                logger.LogError(e, "An error displaying school census senior leadership: {DisplayUrl}", Request.GetDisplayUrl());
                return e is StatusCodeException s ? StatusCode((int)s.Status) : StatusCode(500);
            }
        }
    }

    [HttpPost]
    [Route("senior-leadership")]
    [FeatureGate(FeatureFlags.SeniorLeadership)]
    public IActionResult SeniorLeadership(string urn, int viewAs, int resultAs) => RedirectToAction("SeniorLeadership", new
    {
        urn,
        viewAs,
        resultAs,
    });

    [HttpGet]
    [Produces("application/zip")]
    [ProducesResponseType<byte[]>(StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status500InternalServerError)]
    [Route("download")]
    public async Task<IActionResult> Download(string urn, [FromQuery] string? customDataId)
    {
        using (logger.BeginScope(new
        {
            urn
        }))
        {
            try
            {
                var result = customDataId is not null
                    ? await GetCustomAsync(urn, customDataId)
                    : await GetDefaultAsync(urn);

                KS4ProgressBandings? bandings = null;
                if (await featureManager.IsEnabledAsync(FeatureFlags.KS4ProgressBanding))
                {
                    var urns = result
                        .Where(r => !string.IsNullOrWhiteSpace(r.URN))
                        .Select(r => r.URN!);
                    bandings = await progressBandingsService.GetKS4ProgressBandings([.. urns]);
                }

                return new CsvResults([new CsvResult(MergeProgressBandings(result, bandings), $"census-{urn}.csv")], $"census-{urn}.zip");
            }
            catch (Exception e)
            {
                logger.LogError(e, "An error getting census data: {DisplayUrl}", Request.GetDisplayUrl());
                return StatusCode(500);
            }
        }
    }

    [HttpGet]
    [Produces("application/zip")]
    [ProducesResponseType<byte[]>(StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status500InternalServerError)]
    [Route("senior-leadership/download")]
    public async Task<IActionResult> SeniorLeadershipDownload(string urn)
    {
        using (logger.BeginScope(new
        {
            urn
        }))
        {
            try
            {
                var userData = await UserData(urn);
                var defaultComparatorSet = await comparatorSetApi.GetDefaultSchoolAsync(urn).GetResultOrDefault<SchoolComparatorSet>();

                string[]? userDefinedComparatorSet = null;
                if (userData.ComparatorSet != null)
                {
                    var userDefinedSet = await comparatorSetApi.GetUserDefinedSchoolAsync(urn, userData.ComparatorSet)
                        .GetResultOrDefault<UserDefinedSchoolComparatorSet>();
                    userDefinedComparatorSet = userDefinedSet?.Set;
                }

                var group = await GetSeniorLeadershipAsync(userDefinedComparatorSet, defaultComparatorSet?.Pupil, CensusDimensions.ResultAsOptions.Total);

                return new CsvResults([new CsvResult(group, $"benchmark-senior-leadership-group-{urn}.csv")], $"benchmark-senior-leadership-group-{urn}.zip");
            }
            catch (Exception e)
            {
                logger.LogError(e, "An error downloading senior leadership census data: {DisplayUrl}", Request.GetDisplayUrl());
                return StatusCode(500);
            }
        }
    }

    private async Task<School> School(string urn) => await schoolApi
        .SingleAsync(urn)
        .GetResultOrThrow<School>();

    private async Task<Census?> Census(string urn) => await censusApi
        .Get(urn)
        .GetResultOrDefault<Census>();

    private async Task<(string? CustomData, string? ComparatorSet)> UserData(string urn) => await userDataService
        .GetSchoolDataAsync(User, urn);

    private async Task<Census[]> GetCustomAsync(string urn, string customDataId)
    {
        var set = await schoolComparatorSetService.ReadComparatorSet(urn, customDataId);
        if (set == null || set.Pupil.Length == 0)
        {
            return [];
        }

        var schools = set.Pupil.Where(x => x != urn);
        var setQuery = BuildApiQuery(schools);
        var customQuery = BuildApiQuery();

        var defaultResults = await censusApi.Query(setQuery).GetResultOrDefault<Census[]>() ?? [];
        var customResult = await censusApi.GetCustom(urn, customDataId, customQuery).GetResultOrDefault<Census>();

        return customResult != null
            ? [.. defaultResults, customResult]
            : defaultResults;
    }

    private async Task<Census[]> GetDefaultAsync(string urn)
    {
        var query = BuildApiQuery(await GetSchoolSet(urn));
        var result = await censusApi.Query(query).GetResultOrDefault<Census[]>();
        return result ?? [];
    }

    private async Task<string[]> GetSchoolSet(string id)
    {
        var userData = await userDataService.GetSchoolDataAsync(User, id);
        if (string.IsNullOrEmpty(userData.ComparatorSet))
        {
            var defaultSet = await schoolComparatorSetService.ReadComparatorSet(id);
            return defaultSet?.Pupil ?? [];
        }

        var userDefinedSet = await schoolComparatorSetService.ReadUserDefinedComparatorSet(id, userData.ComparatorSet);
        return userDefinedSet?.Set ?? [];
    }

    private static ApiQuery BuildApiQuery(IEnumerable<string>? urns = null, string? dimension = "Total")
    {
        var query = new ApiQuery()
            .AddIfNotNull("dimension", dimension);

        foreach (var urn in urns ?? [])
        {
            query.AddIfNotNull("urns", urn);
        }

        return query;
    }

    private static ApiQuery BuildResultAsApiQuery(IEnumerable<string> urns, CensusDimensions.ResultAsOptions resultAs)
    {
        var query = new ApiQuery()
            .AddIfNotNull("dimension", resultAs.GetQueryParam());

        foreach (var urn in urns)
        {
            query.AddIfNotNull("urns", urn);
        }

        return query;
    }

    private async Task<SeniorLeadershipGroup[]> GetSeniorLeadershipAsync(string[]? userDefinedComparatorSet, string[]? defaultComparatorSet, CensusDimensions.ResultAsOptions resultAs)
    {
        var set = userDefinedComparatorSet ?? defaultComparatorSet;

        if (set is null or { Length: 0 })
        {
            return [];
        }

        return await schoolApi.QuerySeniorLeadershipAsync(BuildResultAsApiQuery(set, resultAs))
            .GetResultOrThrow<SeniorLeadershipGroup[]>();
    }

    private static IEnumerable<object>? MergeProgressBandings(Census[]? censuses, KS4ProgressBandings? bandings)
    {
        if (censuses == null || bandings == null)
        {
            return censuses;
        }

        return censuses.Select(e => new CensusWithProgress(e, bandings[e.URN]));
    }

    private async Task<string?> BuildChart(string urn, CensusDimensions.ResultAsOptions resultAs, SeniorLeadershipGroup[] group, string chartId)
    {

        var request = new SchoolSeniorLeadershipHorizontalBarChartRequest(
            chartId,
            urn,
            group,
            format => Uri.UnescapeDataString(
                Url.Action("Index", "School", new
                {
                    urn = format
                }) ?? string.Empty),
            resultAs);

        var chartSvg = string.Empty;

        try
        {
            chartSvg = await chartRenderingApi
                .PostHorizontalBarChart(request)
                .GetResultOrDefault<string>() ?? string.Empty;
        }
        catch (Exception e)
        {
            logger.LogWarning(e, "Unable to load chart from API");
        }

        return chartSvg;
    }

    private List<SchoolCensusCategoryViewModel> BuildCategories(
        Dictionary<SchoolCensusCategories.Category, SchoolCensusCategoryData> censusData,
        PerformanceDataResult perf)
    {
        return
        [
            .. SchoolCensusCategories.All
                .Select(category =>
                {
                    var item = censusData[category];
                    var merged = performanceDataService.MergeCensus(item.Data, perf.Bandings, perf.TopRankedPupil);

                    var rows = merged
                        .Select(c => new SchoolCensusDatum
                        {
                            Urn = c.URN,
                            SchoolName = c.SchoolName,
                            LAName = c.LAName,
                            SchoolType = c.SchoolType,
                            TotalPupils = c.TotalPupils,
                            Value = category.GetValue(c),
                            ProgressBanding = c.ProgressBanding,
                            TopRankedAttainment8 = c.TopRankedAttainment8
                        })
                        .OrderByDescending(x => x.Value)
                        .ToArray();

                    return new SchoolCensusCategoryViewModel
                    {
                        Category = category,
                        ResultAs = item.ResultAs,
                        Data = rows
                    };
                })
        ];
    }

    private async Task PopulateChartsAsync(
        string urn,
        List<SchoolCensusCategoryViewModel> categories,
        CensusDimensions.BandingsAsOptions[] bandingsAs,
        bool displayAttainment8)
    {
        var requests = categories.Select(item => new SchoolCensusHorizontalBarChartRequest(
            item.Uuid,
            urn,
            item.Category,
            item.Data,
            format => Uri.UnescapeDataString(Url.Action("Index", "School", new { urn = format }) ?? string.Empty),
            item.ResultAs,
            bandingsAs,
            displayAttainment8));

        try
        {
            var charts = await chartRenderingApi
                .PostHorizontalBarCharts(new PostHorizontalBarChartsRequest<SchoolCensusDatum>(requests))
                .GetResultOrDefault<ChartResponse[]>() ?? [];

            var chartMap = charts
                .Where(c => !string.IsNullOrEmpty(c.Id))
                .GroupBy(c => c.Id!)
                .ToDictionary(g => g.Key, g => g.First().Html);

            foreach (var item in categories)
            {
                if (chartMap.TryGetValue(item.Uuid, out var html))
                {
                    item.ChartSvg = html;
                }
            }
        }
        catch (Exception e)
        {
            logger.LogWarning(e, "Unable to load census charts from API");
        }
    }

    private static void AddResultsAsRouteValues(
        RouteValueDictionary routeValues,
        Dictionary<SchoolCensusCategories.Category, CensusDimensions.ResultAsOptions>? resultsAs)
    {
        if (resultsAs == null)
        {
            return;
        }

        foreach (var (category, value) in resultsAs)
        {
            var allowed = category.GetAllowedResultsAs();
            if (!allowed.Contains(value) || value == category.GetDefaultResultAs())
            {
                continue;
            }

            routeValues.Add(SchoolCensusViewModel.FormFieldNames.ResultAsFor(category), (int)value);
        }
    }

    private record CensusWithProgress : Census
    {
        public CensusWithProgress(Census census, KS4ProgressBanding? banding) : base(census)
        {
            Workforce = census.Workforce;
            WorkforceHeadcount = census.WorkforceHeadcount;
            Teachers = census.Teachers;
            SeniorLeadership = census.SeniorLeadership;
            TeachingAssistant = census.TeachingAssistant;
            TeachingAssistant = census.TeachingAssistant;
            NonClassroomSupportStaff = census.NonClassroomSupportStaff;
            AuxiliaryStaff = census.AuxiliaryStaff;
            PercentTeacherWithQualifiedStatus = census.PercentTeacherWithQualifiedStatus;

            URN = census.URN;
            SchoolName = census.SchoolName;
            SchoolType = census.SchoolType;
            LAName = census.LAName;
            TotalPupils = census.TotalPupils;

            if (banding?.Banding is KS4ProgressBandings.Banding.AboveAverage or KS4ProgressBandings.Banding.WellAboveAverage)
            {
                ProgressBanding = banding.Banding.ToStringValue();
            }
        }

        [PropertyOrder(int.MaxValue)]
        public string? ProgressBanding { get; set; }
    }
}
