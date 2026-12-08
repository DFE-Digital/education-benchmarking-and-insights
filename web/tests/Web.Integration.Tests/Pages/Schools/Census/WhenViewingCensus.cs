using System.Globalization;
using System.Net;
using AngleSharp.Dom;
using AngleSharp.Html.Dom;
using AutoFixture;
using Web.App;
using Web.App.Domain;
using Web.App.Domain.Charts;
using Web.App.Domain.Schools;
using Web.App.Extensions;
using Web.App.ViewModels;
using Xunit;

namespace Web.Integration.Tests.Pages.Schools.Census;

public class WhenViewingCensus(SchoolBenchmarkingWebAppClient client)
    : PageBase<SchoolBenchmarkingWebAppClient>(client)
{
    #region Tests

    [Theory]
    [InlineData(EstablishmentTypes.Academies, true, true, true)]
    [InlineData(EstablishmentTypes.Academies, true, true, false)]
    [InlineData(EstablishmentTypes.Academies, true, false, false)]
    [InlineData(EstablishmentTypes.Academies, false, true, false)]
    [InlineData(EstablishmentTypes.Academies, false, false, false)]
    [InlineData(EstablishmentTypes.Maintained, true, true, true)]
    [InlineData(EstablishmentTypes.Maintained, true, true, false)]
    [InlineData(EstablishmentTypes.Maintained, true, false, false)]
    [InlineData(EstablishmentTypes.Maintained, false, true, false)]
    [InlineData(EstablishmentTypes.Maintained, false, false, false)]
    public async Task CanDisplay(
        string financeType,
        bool ks4ProgressBandingEnabled,
        bool hasProgressIndicatorsWellAboveAverage,
        bool seniorLeadershipEnabled)
    {
        var (page, school, censusRows, characteristics, _) = await SetupNavigateInitPage(
            financeType,
            ks4ProgressBandingEnabled: ks4ProgressBandingEnabled,
            hasProgressIndicatorsWellAboveAverage: hasProgressIndicatorsWellAboveAverage,
            seniorLeadershipEnabled: seniorLeadershipEnabled);

        AssertPageLayout(
            page,
            school,
            censusRows,
            characteristics,
            ks4ProgressBandingEnabled: ks4ProgressBandingEnabled,
            hasProgressIndicatorsWellAboveAverage: hasProgressIndicatorsWellAboveAverage,
            seniorLeadershipEnabled: seniorLeadershipEnabled);
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public async Task CanDisplayLegacyViewWhenSsrChartsDisabled(bool ks4ProgressBandingEnabled)
    {
        var (page, school, _, _, _) = await SetupNavigateInitPage(
            EstablishmentTypes.Academies,
            ks4ProgressBandingEnabled: ks4ProgressBandingEnabled,
            ssrChartsEnabled: false);

        DocumentAssert.AssertPageUrl(page, Paths.SchoolCensus(school.URN).ToAbsolute());
        Assert.Empty(page.QuerySelectorAll("[data-testid='census-category-section']"));
        Assert.NotNull(page.GetElementById(ks4ProgressBandingEnabled ? "compare-your-census-2" : "compare-your-census"));
    }

    [Theory]
    [InlineData(true, false, false)]
    [InlineData(false, false, false)]
    [InlineData(true, true, false)]
    [InlineData(false, true, false)]
    [InlineData(true, false, true)]
    [InlineData(false, false, true)]
    public async Task CanDisplayCorrectComparatorSetDetails(
        bool ks4ProgressBandingEnabled,
        bool withCustomUserData,
        bool withUserDefinedUserData)
    {
        var (page, school, censusRows, characteristics, _) = await SetupNavigateInitPage(
            EstablishmentTypes.Maintained,
            ks4ProgressBandingEnabled: ks4ProgressBandingEnabled,
            hasProgressIndicatorsWellAboveAverage: true,
            withCustomUserData: withCustomUserData,
            withUserDefinedUserData: withUserDefinedUserData);

        AssertPageLayout(
            page,
            school,
            censusRows,
            characteristics,
            ks4ProgressBandingEnabled: ks4ProgressBandingEnabled,
            hasProgressIndicatorsWellAboveAverage: true,
            withCustomUserData: withCustomUserData,
            withUserDefinedUserData: withUserDefinedUserData);
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public async Task CanDisplayCorrectComparatorSetDetailsWhenMissingComparatorSet(bool ks4ProgressBandingEnabled)
    {
        var (page, school, _, _, _) = await SetupNavigateInitPage(
            EstablishmentTypes.Maintained,
            ks4ProgressBandingEnabled: ks4ProgressBandingEnabled,
            withEmptyComparatorSet: true);

        var comparatorSetDetailsElement = page.QuerySelector("[data-testid=comparator-set-details]");
        Assert.NotNull(comparatorSetDetailsElement);

        AssertMissingComparatorSetCreatedComparatorSetDetailsContent(comparatorSetDetailsElement, school);
        Assert.Null(page.QuerySelector(".options-form-and-page-actions"));
        Assert.Empty(page.QuerySelectorAll("[data-testid='census-category-section']"));
    }

    [Theory]
    [InlineData(EstablishmentTypes.Academies)]
    [InlineData(EstablishmentTypes.Maintained)]
    public async Task CanNavigateToCurriculumPlanning(string financeType)
    {
        var (page, school, _, _, _) = await SetupNavigateInitPage(financeType);

        var liElements = page.QuerySelectorAll("ul.app-links > li");
        var anchor = liElements[0].QuerySelector("h3 > a");
        Assert.NotNull(anchor);

        var newPage = await Client.Follow(anchor);

        DocumentAssert.AssertPageUrl(newPage, Paths.SchoolFinancialPlanning(school.URN).ToAbsolute());
    }

    [Theory]
    [InlineData(EstablishmentTypes.Academies)]
    [InlineData(EstablishmentTypes.Maintained)]
    public async Task CanNavigateToCompareCosts(string financeType)
    {
        var (page, school, _, _, _) = await SetupNavigateInitPage(financeType);

        var liElements = page.QuerySelectorAll("ul.app-links > li");
        var anchor = liElements[1].QuerySelector("h3 > a");
        Assert.NotNull(anchor);

        var newPage = await Client.Follow(anchor);

        DocumentAssert.AssertPageUrl(newPage, Paths.SchoolComparison(school.URN).ToAbsolute());
    }

    [Theory]
    [InlineData(EstablishmentTypes.Academies)]
    [InlineData(EstablishmentTypes.Maintained)]
    public async Task CanNavigateToCustomData(string financeType)
    {
        var (page, school, _, _, _) = await SetupNavigateInitPage(financeType);

        var anchor = page.QuerySelector("#custom-data-link");
        Assert.NotNull(anchor);

        var newPage = await Client.Follow(anchor);

        DocumentAssert.AssertPageUrl(newPage, Paths.SchoolCustomData(school.URN).ToAbsolute());
    }

    [Fact]
    public async Task CanDisplayNotFound()
    {
        const string urn = "123456";
        var page = await Client.SetupSchoolWithNotFound()
            .Navigate(Paths.SchoolCensus(urn));

        PageAssert.IsNotFoundPage(page);
        DocumentAssert.AssertPageUrl(page, Paths.SchoolCensus(urn).ToAbsolute(), HttpStatusCode.NotFound);
    }

    [Fact]
    public async Task CanDisplayProblemWithService()
    {
        const string urn = "123456";
        var page = await Client.SetupSchoolWithException()
            .Navigate(Paths.SchoolCensus(urn));

        PageAssert.IsProblemPage(page);
        DocumentAssert.AssertPageUrl(page, Paths.SchoolCensus(urn).ToAbsolute(), HttpStatusCode.InternalServerError);
    }

    [Theory]
    [InlineData(EstablishmentTypes.Academies)]
    [InlineData(EstablishmentTypes.Maintained)]
    public async Task CanDisplayChartWarningWhenChartApiFails(string financeType)
    {
        var (page, school, censusRows, characteristics, _) = await SetupNavigateInitPage(
            financeType,
            chartApiError: true);

        AssertPageLayout(
            page,
            school,
            censusRows,
            characteristics,
            viewAs: (int)Views.ViewAsOptions.Chart,
            chartApiError: true);
    }

    [Fact]
    public async Task CanDisplayDataWarningInTableWhenCensusQueryReturnsEmpty()
    {
        var (page, _, _, _, _) = await SetupNavigateInitPage(
            EstablishmentTypes.Academies,
            emptyCensusQuery: true,
            viewAs: (int)Views.ViewAsOptions.Table);

        var sections = page.QuerySelectorAll("[data-testid='census-category-section']");
        Assert.NotEmpty(sections);

        foreach (var section in sections)
        {
            Assert.Null(section.QuerySelector("table.govuk-table"));
            var warning = section.QuerySelector(".ssr-chart-warning");
            Assert.NotNull(warning);
            Assert.Contains("Unable to display data", warning.TextContent);
        }
    }

    [Theory]
    [InlineData(EstablishmentTypes.Academies, 0, "?viewAs=0")]
    [InlineData(EstablishmentTypes.Academies, 1, "?viewAs=1")]
    [InlineData(EstablishmentTypes.Maintained, 0, "?viewAs=0")]
    [InlineData(EstablishmentTypes.Maintained, 1, "?viewAs=1")]
    public async Task CanSubmitOptionsForViewAs(string financeType, int viewAs, string expectedQueryParams)
    {
        var (page, school, censusRows, characteristics, _) = await SetupNavigateInitPage(financeType);

        var form = page.QuerySelector("form.options-form");
        Assert.NotNull(form);
        var action = form.QuerySelector("button[type='submit']");
        Assert.NotNull(action);

        page = await Client.SubmitForm(form, action, f =>
        {
            f.SetFormValues(new Dictionary<string, string>
            {
                { nameof(SchoolCensusViewModel.ViewAs), viewAs.ToString() }
            });
        });

        AssertPageLayout(
            page,
            school,
            censusRows,
            characteristics,
            viewAs: viewAs,
            expectedQueryParams: expectedQueryParams);
    }

    [Theory]
    [InlineData(EstablishmentTypes.Academies, 0, true, true, "?viewAs=0&bandingsAs=0")]
    [InlineData(EstablishmentTypes.Maintained, 0, true, true, "?viewAs=0&bandingsAs=0")]
    [InlineData(EstablishmentTypes.Academies, 1, true, true, "?viewAs=0&bandingsAs=1")]
    [InlineData(EstablishmentTypes.Maintained, 1, true, true, "?viewAs=0&bandingsAs=1")]
    [InlineData(EstablishmentTypes.Maintained, 0, true, false, "?viewAs=0&bandingsAs=0")]
    [InlineData(EstablishmentTypes.Maintained, 1, false, true, "?viewAs=0&bandingsAs=1")]
    [InlineData(EstablishmentTypes.Maintained, null, true, true, "?viewAs=0")]
    public async Task CanSubmitOptionsForBandingsAs(
        string financeType,
        int? bandingsAs,
        bool hasProgressIndicatorsWellAboveAverage,
        bool hasProgressIndicatorsAboveAverage,
        string expectedQueryParams)
    {
        var (page, school, censusRows, characteristics, _) = await SetupNavigateInitPage(
            financeType,
            hasProgressIndicatorsWellAboveAverage: hasProgressIndicatorsWellAboveAverage,
            hasProgressIndicatorsAboveAverage: hasProgressIndicatorsAboveAverage);

        var form = page.QuerySelector("form.options-form");
        Assert.NotNull(form);
        var action = form.QuerySelector("button[type='submit']");
        Assert.NotNull(action);

        page = await Client.SubmitForm(form, action, f =>
        {
            f.SetFormValues(new Dictionary<string, string>
            {
                { nameof(SchoolCensusViewModel.BandingsAs), bandingsAs?.ToString() ?? string.Empty }
            });
        });

        AssertPageLayout(
            page,
            school,
            censusRows,
            characteristics,
            bandingsAs: bandingsAs,
            expectedQueryParams: expectedQueryParams,
            hasProgressIndicatorsWellAboveAverage: hasProgressIndicatorsWellAboveAverage,
            hasProgressIndicatorsAboveAverage: hasProgressIndicatorsAboveAverage);
    }

    [Theory]
    [InlineData(1, 0, true, true, "?viewAs=1&bandingsAs=0")]
    [InlineData(1, 0, true, false, "?viewAs=1&bandingsAs=0")]
    [InlineData(1, 1, true, true, "?viewAs=1&bandingsAs=1")]
    [InlineData(1, 1, false, true, "?viewAs=1&bandingsAs=1")]
    public async Task CanDisplayProgressBandingsInTable(
        int viewAs,
        int bandingsAs,
        bool hasProgressIndicatorsWellAboveAverage,
        bool hasProgressIndicatorsAboveAverage,
        string expectedQueryParams)
    {
        var (page, school, censusRows, characteristics, _) = await SetupNavigateInitPage(
            EstablishmentTypes.Academies,
            hasProgressIndicatorsWellAboveAverage: hasProgressIndicatorsWellAboveAverage,
            hasProgressIndicatorsAboveAverage: hasProgressIndicatorsAboveAverage);

        var form = page.QuerySelector("form.options-form");
        Assert.NotNull(form);
        var action = form.QuerySelector("button[type='submit']");
        Assert.NotNull(action);

        page = await Client.SubmitForm(form, action, f =>
        {
            f.SetFormValues(new Dictionary<string, string>
            {
                { nameof(SchoolCensusViewModel.ViewAs), viewAs.ToString() },
                { nameof(SchoolCensusViewModel.BandingsAs), bandingsAs.ToString() }
            });
        });

        AssertPageLayout(
            page,
            school,
            censusRows,
            characteristics,
            viewAs: viewAs,
            bandingsAs: bandingsAs,
            expectedQueryParams: expectedQueryParams,
            hasProgressIndicatorsWellAboveAverage: hasProgressIndicatorsWellAboveAverage,
            hasProgressIndicatorsAboveAverage: hasProgressIndicatorsAboveAverage);
    }

    [Theory]
    [InlineData(EstablishmentTypes.Academies)]
    [InlineData(EstablishmentTypes.Maintained)]
    public async Task CanSubmitOptionsForDisplayAttainment8(string financeType)
    {
        var (page, school, _, _, _) = await SetupNavigateInitPage(
            financeType,
            ks4ProgressBandingEnabled: false,
            attainment8Enabled: true,
            hasAttainment8: true);

        AssertAttainment8CheckboxForm(page, isChecked: false);

        var form = page.QuerySelector("form.options-form");
        Assert.NotNull(form);
        var action = form.QuerySelector("button[type='submit']");
        Assert.NotNull(action);

        page = await Client.SubmitForm(form, action, f =>
        {
            f.SetFormValues(new Dictionary<string, string>
            {
                { nameof(SchoolCensusViewModel.DisplayAttainment8), "true" }
            });
        });

        DocumentAssert.AssertPageUrl(
            page,
            $"{Paths.SchoolCensus(school.URN)}?viewAs=0&displayAttainment8=True".ToAbsolute());

        AssertAttainment8CheckboxForm(page, isChecked: true);
    }

    [Theory]
    [InlineData(EstablishmentTypes.Academies)]
    [InlineData(EstablishmentTypes.Maintained)]
    public async Task CanDisplayAttainment8DataSourceWhenTop5Attainment8Selected(string financeType)
    {
        var (page, _, _, _, _) = await SetupNavigateInitPage(
            financeType,
            ks4ProgressBandingEnabled: false,
            attainment8Enabled: true,
            hasAttainment8: true,
            displayAttainment8: true);

        AssertAttainment8DataSourceText(page);
    }

    [Theory]
    [InlineData(EstablishmentTypes.Academies)]
    [InlineData(EstablishmentTypes.Maintained)]
    public async Task CanDisplayCorrect5SchoolsWithAttainment8ValueInTable(string financeType)
    {
        var (page, _, censusRows, _, top5Urns) = await SetupNavigateInitPage(
            financeType,
            ks4ProgressBandingEnabled: false,
            attainment8Enabled: true,
            hasAttainment8: true,
            displayAttainment8: true,
            viewAs: (int)Views.ViewAsOptions.Table);

        Assert.Equal(5, top5Urns.Length);
        AssertAttainment8TableSection(page, censusRows, top5Urns);
    }

    [Theory]
    [InlineData(Views.ViewAsOptions.Chart, "View graph as")]
    [InlineData(Views.ViewAsOptions.Table, "View table as")]
    public async Task CanDisplayPerCategoryResultsSelectorWithExpectedLabel(
        Views.ViewAsOptions viewAs,
        string expectedLabel)
    {
        var (page, _, _, _, _) = await SetupNavigateInitPage(
            EstablishmentTypes.Academies,
            viewAs: (int)viewAs);

        foreach (var category in SchoolCensusCategories.All)
        {
            var section = page.GetElementById($"school-census-{category.ToString().ToSlug()}");
            Assert.NotNull(section);

            var select = section.QuerySelector("select.govuk-select");
            var label = section.QuerySelector("label.govuk-label");

            if (category.GetAllowedResultsAs().Length > 0)
            {
                Assert.NotNull(select);
                Assert.NotNull(label);
                Assert.Equal(expectedLabel, label.TextContent.Trim());
            }
            else
            {
                Assert.Null(select);
            }
        }
    }

    [Theory]
    [InlineData(true, false)]
    [InlineData(false, true)]
    public async Task CanSubmitPerCategoryResultsAsPreservingActiveOptionsAndFragment(
        bool useProgressBanding,
        bool useAttainment8)
    {
        var categoriesWithMultipleOptions = SchoolCensusCategories.All
            .Where(c => c.GetAllowedResultsAs().Length > 1)
            .ToArray();

        var targetCategory = categoriesWithMultipleOptions[0];
        var otherCategory = categoriesWithMultipleOptions[1];

        var targetOption = targetCategory.GetAllowedResultsAs()
            .First(o => o != targetCategory.GetDefaultResultAs());
        var otherOption = otherCategory.GetAllowedResultsAs()
            .First(o => o != otherCategory.GetDefaultResultAs());

        var (page, _, _, _, _) = await SetupNavigateInitPage(
            EstablishmentTypes.Academies,
            ks4ProgressBandingEnabled: useProgressBanding,
            hasProgressIndicatorsWellAboveAverage: useProgressBanding,
            attainment8Enabled: useAttainment8,
            hasAttainment8: useAttainment8,
            displayAttainment8: useAttainment8,
            viewAs: (int)Views.ViewAsOptions.Table,
            bandingsAs: useProgressBanding ? (int)CensusDimensions.BandingsAsOptions.WellAbove : null,
            resultsAs: new Dictionary<SchoolCensusCategories.Category, CensusDimensions.ResultAsOptions>
            {
                { otherCategory, otherOption }
            });

        var targetSectionId = $"school-census-{targetCategory.ToString().ToSlug()}";
        var targetSection = page.GetElementById(targetSectionId);
        Assert.NotNull(targetSection);

        var form = targetSection.QuerySelector("form");
        Assert.NotNull(form);

        var fragmentInput = form.QuerySelector($"input[name='{SchoolCensusViewModel.FormFieldNames.Fragment}']");
        Assert.NotNull(fragmentInput);
        Assert.Equal(targetSectionId, fragmentInput.GetAttribute("value"));

        var action = form.QuerySelector("button[type='submit']");
        Assert.NotNull(action);

        var targetFieldName = SchoolCensusViewModel.FormFieldNames.ResultAsFor(targetCategory);
        var otherFieldName = SchoolCensusViewModel.FormFieldNames.ResultAsFor(otherCategory);

        var nextPage = await Client.SubmitForm(form, action, f =>
        {
            f.SetFormValues(new Dictionary<string, string>
            {
                { targetFieldName, ((int)targetOption).ToString() }
            });
        });

        var redirectUri = new Uri(nextPage.Url);
        var unescapedQuery = Uri.UnescapeDataString(redirectUri.Query);

        Assert.Contains("viewAs=1", unescapedQuery);
        Assert.Contains($"{targetFieldName}={(int)targetOption}", unescapedQuery);
        Assert.Contains($"{otherFieldName}={(int)otherOption}", unescapedQuery);
        Assert.Equal($"#{targetSectionId}", redirectUri.Fragment);

        if (useProgressBanding)
        {
            Assert.Contains("bandingsAs=0", unescapedQuery);
            Assert.DoesNotContain("displayAttainment8", unescapedQuery);
        }

        if (useAttainment8)
        {
            Assert.Contains("displayAttainment8=True", unescapedQuery);
            Assert.DoesNotContain("bandingsAs", unescapedQuery);
        }

        var updatedTargetSection = nextPage.GetElementById(targetSectionId);
        Assert.NotNull(updatedTargetSection);

        var selectedTargetOption = updatedTargetSection.QuerySelector("select.govuk-select option[selected]");
        Assert.NotNull(selectedTargetOption);
        Assert.Equal(((int)targetOption).ToString(), selectedTargetOption.GetAttribute("value"));

        var headers = updatedTargetSection.QuerySelectorAll("thead th").Select(h => h.TextContent.Trim()).ToArray();
        Assert.Contains(targetCategory.GetTableHeader(targetOption), headers);
    }

    #endregion

    #region Methods

    private async Task<(IHtmlDocument page, School school, App.Domain.Census[] censusRows, SchoolCharacteristic[] characteristics, string[] top5Urns)> SetupNavigateInitPage(
        string financeType,
        bool ks4ProgressBandingEnabled = true,
        bool withCustomUserData = false,
        bool withUserDefinedUserData = false,
        bool withEmptyComparatorSet = false,
        bool ssrChartsEnabled = true,
        bool seniorLeadershipEnabled = false,
        bool chartApiError = false,
        bool emptyCensusQuery = false,
        bool hasProgressIndicatorsWellAboveAverage = false,
        bool hasProgressIndicatorsAboveAverage = false,
        bool attainment8Enabled = false,
        bool hasAttainment8 = false,
        bool displayAttainment8 = false,
        int viewAs = 0,
        int? bandingsAs = null,
        Dictionary<SchoolCensusCategories.Category, CensusDimensions.ResultAsOptions>? resultsAs = null)
    {
        var school = Fixture.Build<School>()
            .With(x => x.URN, "123456")
            .With(x => x.FinanceType, financeType)
            .With(x => x.TrustCompanyNumber, financeType == EstablishmentTypes.Academies ? "87654321" : string.Empty)
            .Create();

        // 7 schools (1 target + 6 comparators) so top-5 Attainment 8 excludes target and leaves 1 comparator untagged
        var censusRows = Fixture.Build<App.Domain.Census>()
            .CreateMany(7)
            .ToArray();

        censusRows[0].URN = school.URN;
        censusRows[0].SchoolName = school.SchoolName;

        var allUrns = censusRows.Select(x => x.URN!).ToArray();

        var comparatorSet = Fixture.Build<SchoolComparatorSet>()
            .With(x => x.Building, allUrns)
            .With(x => x.Pupil, allUrns)
            .Create();

        var emptyComparatorSet = Fixture.Build<SchoolComparatorSet>()
            .Without(x => x.Building)
            .Without(x => x.Pupil)
            .Create();

        var bandings = new List<string>();
        if (hasProgressIndicatorsWellAboveAverage)
        {
            bandings.Add("Well above average");
        }
        if (hasProgressIndicatorsAboveAverage)
        {
            bandings.Add("Above average");
        }
        while (bandings.Count < censusRows.Length)
        {
            bandings.Add("Below average");
        }

        var top5Urns = new List<string>();

        var characteristics = censusRows
            .Select((c, i) =>
            {
                decimal? attainmentScore = null;
                if (!hasAttainment8)
                {
                    return Fixture.Build<SchoolCharacteristic>()
                        .With(x => x.URN, c.URN)
                        .With(x => x.KS4ProgressBanding, bandings[i])
                        .With(x => x.Attainment8, attainmentScore)
                        .Create();
                }

                if (c.URN == school.URN)
                {
                    attainmentScore = 55.0m;
                }
                else if (top5Urns.Count < 5)
                {
                    attainmentScore = 90.0m - (top5Urns.Count * 10);
                    top5Urns.Add(c.URN!);
                }
                else
                {
                    attainmentScore = 10.0m;
                }

                return Fixture.Build<SchoolCharacteristic>()
                    .With(x => x.URN, c.URN)
                    .With(x => x.KS4ProgressBanding, bandings[i])
                    .With(x => x.Attainment8, attainmentScore)
                    .Create();
            })
            .ToArray();

        var customUserData = new[]
        {
            new UserData
            {
                Type = "custom-data",
                Id = "123",
                Status = "complete"
            }
        };

        var userDefinedSetUserData = new[]
        {
            new UserData
            {
                Type = "comparator-set",
                Id = "456"
            }
        };

        var disabledFeatures = new List<string>();
        if (!ks4ProgressBandingEnabled)
        {
            disabledFeatures.Add(FeatureFlags.KS4ProgressBanding);
        }
        if (!ssrChartsEnabled)
        {
            disabledFeatures.Add(FeatureFlags.SchoolCensusSsrCharts);
        }
        if (!seniorLeadershipEnabled)
        {
            disabledFeatures.Add(FeatureFlags.SeniorLeadership);
        }
        if (!attainment8Enabled)
        {
            disabledFeatures.Add(FeatureFlags.Attainment8);
        }

        var horizontalBarChart = new ChartResponse
        {
            Html = "<svg />"
        };

        var configuredClient = Client
            .SetupDisableFeatureFlags([.. disabledFeatures])
            .SetupEstablishment(school)
            .SetupSchool(school, characteristics: characteristics)
            .SetupInsights()
            .SetupSchoolInsight(characteristics)
            .SetupExpenditure(school)
            .SetupUserData(withUserDefinedUserData
                ? userDefinedSetUserData
                : withCustomUserData
                    ? customUserData
                    : null)
            .SetupCensus(
                school: school,
                census: censusRows[0],
                censuses: emptyCensusQuery ? [] : censusRows)
            .SetupComparatorSet(school, withEmptyComparatorSet ? emptyComparatorSet : comparatorSet)
            .SetupChartRendering<SchoolCensusDatum>(horizontalBarChart);

        if (withUserDefinedUserData)
        {
            var userDefinedComparatorSet = Fixture.Build<UserDefinedSchoolComparatorSet>()
                .With(x => x.Set, allUrns)
                .Create();

            configuredClient.SetupComparatorSet(school, userDefinedComparatorSet);
        }

        if (chartApiError)
        {
            configuredClient.SetupChartRenderingWithException<SchoolCensusDatum>();
        }

        var queryParams = new List<string>();
        if (viewAs != 0)
        {
            queryParams.Add($"viewAs={viewAs}");
        }
        if (displayAttainment8)
        {
            queryParams.Add("displayAttainment8=true");
        }
        if (bandingsAs.HasValue)
        {
            queryParams.Add($"bandingsAs={bandingsAs.Value}");
        }
        if (resultsAs != null)
        {
            foreach (var (category, option) in resultsAs)
            {
                queryParams.Add($"{Uri.EscapeDataString(SchoolCensusViewModel.FormFieldNames.ResultAsFor(category))}={(int)option}");
            }
        }

        var queryString = queryParams.Count > 0 ? $"?{string.Join("&", queryParams)}" : string.Empty;
        var page = await configuredClient.Navigate($"{Paths.SchoolCensus(school.URN)}{queryString}");

        return (page, school, censusRows, characteristics, [.. top5Urns]);
    }

    private static void AssertPageLayout(
        IHtmlDocument page,
        School school,
        App.Domain.Census[] censusRows,
        SchoolCharacteristic[] characteristics,
        bool ks4ProgressBandingEnabled = true,
        bool seniorLeadershipEnabled = false,
        bool withCustomUserData = false,
        bool withUserDefinedUserData = false,
        bool chartApiError = false,
        int viewAs = 0,
        int? bandingsAs = null,
        string expectedQueryParams = "",
        bool hasProgressIndicatorsWellAboveAverage = false,
        bool hasProgressIndicatorsAboveAverage = false)
    {
        var expectedBreadcrumbs = new[]
        {
            ("Home", Paths.ServiceHome.ToAbsolute()),
            ("Your school", Paths.SchoolHome(school.URN).ToAbsolute())
        };

        var hasProgressIndicators = hasProgressIndicatorsWellAboveAverage || hasProgressIndicatorsAboveAverage;

        DocumentAssert.AssertPageUrl(page, $"{Paths.SchoolCensus(school.URN)}{expectedQueryParams}".ToAbsolute());
        DocumentAssert.Breadcrumbs(page, expectedBreadcrumbs);
        DocumentAssert.TitleAndH1(
            page,
            "Benchmark pupil and workforce data - Financial Benchmarking and Insights Tool - GOV.UK",
            "Benchmark pupil and workforce data");

        var dataSourceElement = page.QuerySelector("div[data-test-id='data-source-wrapper']");
        Assert.NotNull(dataSourceElement);
        AssertDataSource(dataSourceElement, school, ks4ProgressBandingEnabled, hasProgressIndicators);

        var comparatorSetDetailsElement = page.QuerySelector("[data-testid=comparator-set-details]");
        Assert.NotNull(comparatorSetDetailsElement);
        AssertComparatorSetDetails(comparatorSetDetailsElement, school, ks4ProgressBandingEnabled, withCustomUserData, withUserDefinedUserData);

        var form = page.QuerySelector("form.options-form");
        Assert.NotNull(form);
        AssertFormOptions(
            form,
            viewAs,
            bandingsAs,
            hasProgressIndicatorsWellAboveAverage,
            hasProgressIndicatorsAboveAverage,
            ks4ProgressBandingEnabled);

        var downloadButton = page.QuerySelectorAll("a[role='button']")
            .FirstOrDefault(x => x.TextContent.Trim() == "Download page data");
        Assert.NotNull(downloadButton);

        if (viewAs == (int)Views.ViewAsOptions.Chart)
        {
            AssertChartSections(page, chartApiError);
        }
        else
        {
            AssertTableSections(
                page,
                school,
                censusRows,
                characteristics,
                ks4ProgressBandingEnabled,
                hasProgressIndicatorsWellAboveAverage,
                hasProgressIndicatorsAboveAverage,
                bandingsAs);
        }

        var seniorLeadershipSection = page.GetElementById(
            $"school-census-{nameof(SchoolCensusCategories.Category.SeniorLeadershipFte).ToSlug()}");
        Assert.NotNull(seniorLeadershipSection);

        var seniorLeadershipLink = seniorLeadershipSection.QuerySelectorAll("a")
            .FirstOrDefault(a => a.TextContent.Contains("View more details on the composition of Senior Leadership"));

        if (seniorLeadershipEnabled)
        {
            DocumentAssert.Link(
                seniorLeadershipLink,
                "View more details on the composition of Senior Leadership",
                $"{Paths.SchoolCensus(school.URN)}/senior-leadership".ToAbsolute());
        }
        else
        {
            Assert.Null(seniorLeadershipLink);
        }

        var toolsSection = page.GetElementById("benchmarking-and-planning-tools");
        Assert.NotNull(toolsSection);
        DocumentAssert.Heading2(toolsSection, "Benchmarking and planning tools");

        var toolsLinks = toolsSection.ChildNodes.QuerySelectorAll("ul> li > h3 > a").ToList();
        Assert.Equal(2, toolsLinks.Count);

        DocumentAssert.Link(
            toolsLinks[0],
            "Curriculum and financial planning",
            Paths.SchoolFinancialPlanning(school.URN).ToAbsolute());
        DocumentAssert.Link(
            toolsLinks[1],
            "Benchmark spending",
            Paths.SchoolComparison(school.URN).ToAbsolute());
    }

    private static void AssertFormOptions(
        IElement form,
        int viewAs = 0,
        int? bandingsAs = null,
        bool hasProgressIndicatorsWellAboveAverage = false,
        bool hasProgressIndicatorsAboveAverage = false,
        bool ks4ProgressBandingEnabled = true)
    {
        var hasProgressIndicators = hasProgressIndicatorsWellAboveAverage || hasProgressIndicatorsAboveAverage;
        var shouldShowProgressIndicators = ks4ProgressBandingEnabled && hasProgressIndicators;

        var viewAsContainer = form.QuerySelector("#ViewAs");
        Assert.NotNull(viewAsContainer);

        var radioInputs = viewAsContainer.QuerySelectorAll("input[type='radio']");
        Assert.Equal(Views.All.Length, radioInputs.Length);

        foreach (var view in Views.All)
        {
            var value = ((int)view).ToString();
            var input = radioInputs.FirstOrDefault(x => x.GetAttribute("value") == value);
            Assert.NotNull(input);
            Assert.Equal(viewAs == (int)view, input.HasAttribute("checked"));
        }

        var progressCheckboxes = form.QuerySelector("[data-test-id=progress-checkboxes]");
        if (!shouldShowProgressIndicators)
        {
            Assert.Null(progressCheckboxes);
            return;
        }

        Assert.NotNull(progressCheckboxes);

        var wellAboveAverageCheckbox = progressCheckboxes.QuerySelector("#banding-WellAbove");
        var aboveAverageCheckbox = progressCheckboxes.QuerySelector("#banding-Above");

        if (hasProgressIndicatorsWellAboveAverage)
        {
            Assert.NotNull(wellAboveAverageCheckbox);
            Assert.Equal(bandingsAs == 0, wellAboveAverageCheckbox.HasAttribute("checked"));
        }
        else
        {
            Assert.Null(wellAboveAverageCheckbox);
        }

        if (hasProgressIndicatorsAboveAverage)
        {
            Assert.NotNull(aboveAverageCheckbox);
            Assert.Equal(bandingsAs == 1, aboveAverageCheckbox.HasAttribute("checked"));
        }
        else
        {
            Assert.Null(aboveAverageCheckbox);
        }
    }

    private static void AssertChartSections(IHtmlDocument page, bool chartError = false)
    {
        var sections = page.QuerySelectorAll("[data-testid='census-category-section']");
        Assert.Equal(SchoolCensusCategories.All.Length, sections.Length);

        foreach (var category in SchoolCensusCategories.All)
        {
            var section = page.GetElementById($"school-census-{category.ToString().ToSlug()}");
            Assert.NotNull(section);
            DocumentAssert.Heading2(section, category.GetHeading());

            var chartActions = section.QuerySelector("[data-chart-actions]");
            Assert.NotNull(chartActions);
            Assert.Equal(category.GetHeading(), chartActions.GetAttribute("data-title"));

            var chartContainer = section.QuerySelector(".costs-chart-container");
            var chartWarning = section.QuerySelector(".ssr-chart-warning");

            if (chartError)
            {
                Assert.NotNull(chartWarning);
                Assert.Contains("Unable to display chart", chartWarning.TextContent);
                Assert.Null(chartContainer);
            }
            else
            {
                Assert.NotNull(chartContainer);
                Assert.Equal(chartContainer.Id, chartActions.GetAttribute("data-element-id"));
                Assert.NotNull(chartContainer.QuerySelector(".ssr-chart"));
                Assert.Null(chartWarning);
            }
        }
    }

    private static void AssertTableSections(
        IHtmlDocument page,
        School school,
        App.Domain.Census[] censusRows,
        SchoolCharacteristic[] characteristics,
        bool ks4ProgressBandingEnabled = true,
        bool hasProgressIndicatorsWellAboveAverage = false,
        bool hasProgressIndicatorsAboveAverage = false,
        int? bandingsAs = null)
    {
        Assert.Empty(page.QuerySelectorAll("[data-chart-actions]"));

        var sections = page.QuerySelectorAll("[data-testid='census-category-section']");
        Assert.Equal(SchoolCensusCategories.All.Length, sections.Length);

        var showBandingColumn = bandingsAs.HasValue;

        foreach (var category in SchoolCensusCategories.All)
        {
            var section = page.GetElementById($"school-census-{category.ToString().ToSlug()}");
            Assert.NotNull(section);

            var defaultResultAs = category.GetDefaultResultAs();
            var headers = section.QuerySelectorAll("thead th").Select(h => h.TextContent.Trim()).ToArray();
            Assert.Contains(category.GetTableHeader(defaultResultAs), headers);

            if (showBandingColumn)
            {
                Assert.Contains("Progress 8 banding", headers);
            }
            else
            {
                Assert.DoesNotContain("Progress 8 banding", headers);
            }

            var rows = section.QuerySelectorAll("tbody tr");
            Assert.Equal(censusRows.Length, rows.Length);

            foreach (var row in rows)
            {
                var cells = row.QuerySelectorAll("td");
                var schoolName = cells[0].TextContent.Trim();
                var expected = censusRows.Single(c => c.SchoolName == schoolName);

                Assert.Equal(expected.URN == school.URN, cells[0].ClassList.Contains("govuk-!-font-weight-bold"));
                DocumentAssert.Link(
                    cells[0].QuerySelector("a"),
                    expected.SchoolName!,
                    Paths.SchoolHome(expected.URN).ToAbsolute());

                Assert.Equal(expected.LAName, cells[1].TextContent.Trim());
                Assert.Equal(expected.SchoolType, cells[2].TextContent.Trim());
                Assert.Equal(expected.TotalPupils?.ToString("N0", CultureInfo.InvariantCulture) ?? string.Empty, cells[3].TextContent.Trim());
                Assert.Equal(category.GetFormattedValue(defaultResultAs, category.GetValue(expected)), cells[4].TextContent.Trim());

                if (!showBandingColumn)
                {
                    Assert.Equal(5, cells.Length);
                    continue;
                }

                var bandingCellText = cells[5].TextContent.Trim();
                var shouldShowWellAbove = ks4ProgressBandingEnabled && hasProgressIndicatorsWellAboveAverage && bandingsAs == 0;
                var shouldShowAbove = ks4ProgressBandingEnabled && hasProgressIndicatorsAboveAverage && bandingsAs == 1;

                var banding = characteristics.Single(c => c.URN == expected.URN).KS4ProgressBanding;
                var expectedBandingText =
                    (banding == "Well above average" && shouldShowWellAbove) ||
                    (banding == "Above average" && shouldShowAbove)
                        ? banding
                        : string.Empty;

                Assert.Equal(expectedBandingText, bandingCellText);
            }
        }
    }

    private static void AssertDataSource(
        IElement dataSourceElement,
        School school,
        bool ks4ProgressBandingEnabled,
        bool hasProgressIndicators)
    {
        var inset = dataSourceElement.QuerySelector(".govuk-inset-text");
        Assert.NotNull(inset);
        var text = inset.QuerySelectorAll("p");
        Assert.NotNull(text);

        if (ks4ProgressBandingEnabled && hasProgressIndicators)
        {
            Assert.Equal(2, text.Length);
            DocumentAssert.TextEqual(
                text[0],
                "Workforce data is taken from the workforce census. Pupil data is taken from the school census data set in January.");
            DocumentAssert.TextEqual(
                text[1],
                "Progress 8 data uses the latest data available from the academic year 2023 to 2024 and is taken from Compare school and college performance in England",
                true);
            DocumentAssert.Link(
                text[1].QuerySelector("a"),
                "Compare school and college performance in England",
                $"https://www.compare-school-performance.service.gov.uk/school/{school.URN}");
        }
        else
        {
            Assert.Equal(1, text.Length);
            DocumentAssert.TextEqual(
                text[0],
                "Workforce data is taken from the workforce census. Pupil data is taken from the school census data set in January.");
        }
    }

    private static void AssertComparatorSetDetails(
        IElement comparatorSetDetailsElement,
        School school,
        bool ks4ProgressBandingEnabled,
        bool withCustomUserData,
        bool withUserDefinedUserData)
    {
        if (ks4ProgressBandingEnabled)
        {
            DocumentAssert.Heading2(comparatorSetDetailsElement, "How data is presented");
        }

        if (withCustomUserData)
        {
            AssertCustomDataCreatedComparatorSetDetailsContent(comparatorSetDetailsElement, school);
        }
        else if (withUserDefinedUserData)
        {
            AssertUserDefinedSetCreatedComparatorSetDetailsContent(comparatorSetDetailsElement, school);
        }
        else
        {
            AssertComparatorSetDetailsDefaultContent(comparatorSetDetailsElement, school);
        }
    }

    private static void AssertComparatorSetDetailsDefaultContent(IElement comparatorSetDetailsElement, School school)
    {
        var introParagraphs = comparatorSetDetailsElement.QuerySelectorAll("p.govuk-body");
        Assert.Equal(1, introParagraphs.Length);
        Assert.Equal("You can:", introParagraphs[0].TextContent.Trim());

        var listItems = comparatorSetDetailsElement.QuerySelectorAll("ul[data-testid='actions-list'] li");
        Assert.Equal(3, listItems.Length);

        DocumentAssert.TextEqual(listItems[0], "view the set of similar schools we've chosen to benchmark this school's pupil and workforce data against", true);
        DocumentAssert.Link(listItems[0].QuerySelector("a"), "view the set of similar schools we've chosen", Paths.SchoolComparatorsWorkforce(school.URN).ToAbsolute());

        DocumentAssert.TextEqual(listItems[1], "create or save your own set of schools to benchmark against", true);
        DocumentAssert.Link(listItems[1].QuerySelector("a"), "create or save your own set of schools", Paths.SchoolComparatorsCreate(school.URN).ToAbsolute());

        DocumentAssert.TextEqual(listItems[2], "change the data for this school", true);
        DocumentAssert.Link(listItems[2].QuerySelector("a"), "change the data", Paths.SchoolCustomData(school.URN).ToAbsolute());
    }

    private static void AssertMissingComparatorSetCreatedComparatorSetDetailsContent(IElement comparatorSetDetailsElement, School school)
    {
        var introParagraphs = comparatorSetDetailsElement.QuerySelectorAll("p.govuk-body");
        Assert.Equal(2, introParagraphs.Length);
        DocumentAssert.TextEqual(introParagraphs[0], "There is not enough information available to create a set of similar schools.", true);
        DocumentAssert.TextEqual(introParagraphs[1], "You can:");

        var listItems = comparatorSetDetailsElement.QuerySelectorAll("ul[data-testid='actions-list'] li");
        Assert.Equal(2, listItems.Length);

        DocumentAssert.TextEqual(listItems[0], "create or save your own set of schools to benchmark against", true);
        DocumentAssert.Link(listItems[0].QuerySelector("a"), "create or save your own set of schools", Paths.SchoolComparatorsCreate(school.URN).ToAbsolute());

        DocumentAssert.TextEqual(listItems[1], "change the data for this school", true);
        DocumentAssert.Link(listItems[1].QuerySelector("a"), "change the data", Paths.SchoolCustomData(school.URN).ToAbsolute());
    }

    private static void AssertUserDefinedSetCreatedComparatorSetDetailsContent(IElement comparatorSetDetailsElement, School school)
    {
        var paragraphs = comparatorSetDetailsElement.QuerySelectorAll(":scope > p.govuk-body");
        Assert.NotNull(paragraphs);
        Assert.Equal(2, paragraphs.Length);

        DocumentAssert.TextEqual(paragraphs[0], "You are now comparing with your chosen schools.");
        DocumentAssert.TextEqual(paragraphs[1], "Change your similar schools.");
        DocumentAssert.Link(paragraphs[1].QuerySelector("a"), "Change your similar schools.", Paths.SchoolComparatorsUserDefined(school.URN).ToAbsolute());
    }

    private static void AssertCustomDataCreatedComparatorSetDetailsContent(IElement comparatorSetDetailsElement, School school)
    {
        var paragraphs = comparatorSetDetailsElement.QuerySelectorAll(":scope > p.govuk-body");
        Assert.NotNull(paragraphs);
        Assert.Equal(2, paragraphs.Length);

        DocumentAssert.TextEqual(paragraphs[0], "The information displayed is the originally reported data, not the customised data that was provided.");
        DocumentAssert.TextEqual(paragraphs[1], "You can:");

        var listItems = comparatorSetDetailsElement.QuerySelectorAll("ul[data-testid='actions-list'] li");
        Assert.Equal(2, listItems.Length);

        DocumentAssert.TextEqual(listItems[0], "view the set of similar schools we've chosen to benchmark this school's pupil and workforce data against", true);
        DocumentAssert.Link(listItems[0].QuerySelector("a"), "view the set of similar schools we've chosen", Paths.SchoolComparatorsWorkforce(school.URN).ToAbsolute());

        DocumentAssert.TextEqual(listItems[1], "view custom data set");
        DocumentAssert.Link(listItems[1].QuerySelector("a"), "view custom data set", Paths.SchoolCustomisedData(school.URN).ToAbsolute());
    }

    private static void AssertAttainment8CheckboxForm(IHtmlDocument page, bool isChecked)
    {
        var attainmentCheckboxes = page.QuerySelector("[data-test-id='attainment8-checkboxes']");
        Assert.NotNull(attainmentCheckboxes);

        var checkbox = attainmentCheckboxes.QuerySelector("input#DisplayAttainment8");
        Assert.NotNull(checkbox);
        Assert.Equal(isChecked, checkbox.HasAttribute("checked"));

        var hint = page.QuerySelector("#attainment-top5-hint");
        if (isChecked)
        {
            Assert.NotNull(hint);
            Assert.Equal("Of similar schools, excluding this one", hint.TextContent.Trim());
        }
        else
        {
            Assert.Null(hint);
        }
    }

    private static void AssertAttainment8DataSourceText(IHtmlDocument page)
    {
        var dataSourceElement = page.QuerySelector("div[data-test-id='data-source-wrapper']");
        Assert.NotNull(dataSourceElement);

        Assert.Contains("Attainment 8", dataSourceElement.TextContent);
        Assert.Contains("Compare school and college performance in England", dataSourceElement.TextContent);
    }

    private static void AssertAttainment8TableSection(
        IHtmlDocument page,
        App.Domain.Census[] censusRows,
        string[] top5Urns)
    {
        var sections = page.QuerySelectorAll("[data-testid='census-category-section']");
        Assert.NotEmpty(sections);

        foreach (var section in sections)
        {
            var headers = section.QuerySelectorAll("thead th").Select(h => h.TextContent.Trim()).ToArray();
            Assert.Contains(ChartLegendLabels.TopRankedAttainment8, headers);

            var rows = section.QuerySelectorAll("tbody tr");
            Assert.Equal(censusRows.Length, rows.Length);

            var top5RenderedCount = 0;

            foreach (var row in rows)
            {
                var schoolAnchor = row.QuerySelector("td:first-child a");
                Assert.NotNull(schoolAnchor);

                var href = schoolAnchor.GetAttribute("href") ?? string.Empty;
                var rowUrn = href.Split('/', StringSplitOptions.RemoveEmptyEntries).Last();

                var lastCell = row.QuerySelectorAll("td").Last();
                var tag = lastCell.QuerySelector(".govuk-tag.app-attainment8-tag");

                if (top5Urns.Contains(rowUrn))
                {
                    Assert.NotNull(tag);
                    Assert.Equal(ChartLegendLabels.TopRankedAttainment8, tag.TextContent.Trim());
                    top5RenderedCount++;
                }
                else
                {
                    Assert.Null(tag);
                    Assert.Empty(lastCell.TextContent.Trim());
                }
            }

            Assert.Equal(5, top5RenderedCount);
        }
    }

    #endregion
}
