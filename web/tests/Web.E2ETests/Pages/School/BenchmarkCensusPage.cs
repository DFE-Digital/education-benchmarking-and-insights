using Microsoft.Playwright;
using Xunit;

namespace Web.E2ETests.Pages.School;

public enum CensusChartNames
{
    SchoolWorkforce,
    TotalNumberOfTeacher,
    SeniorLeadership,
    TeachingAssistant,
    NonClassRoomSupportStaff,
    AuxiliaryStaff,
    SchoolWorkforceHeadcount
}

public class BenchmarkCensusPage(IPage page)
{
    private ILocator PageH1Heading => page.Locator(Selectors.H1);

    //private ILocator Breadcrumbs => page.Locator(Selectors.GovBreadcrumbs);
    private ILocator ViewAsTableRadio => page.Locator(Selectors.ModeTable);
    private ILocator ViewAsChartRadio => page.Locator(Selectors.ModeChart);
    private ILocator Charts => page.Locator(Selectors.Charts);
    private ILocator SchoolWorkforceDimension => page.Locator(Selectors.SchoolWorkforceDimension);
    private ILocator TotalNumberOfTeacherDimension => page.Locator(Selectors.TotalNumberOfTeacherDimension);
    private ILocator SeniorLeadershipDimension => page.Locator(Selectors.SeniorLeadershipDimension);
    private ILocator TeachingAssistantDimension => page.Locator(Selectors.TeachingAssistantDimension);
    private ILocator NonClassRoomSupportStaffDimension => page.Locator(Selectors.NonClassRoomSupportStaffDimension);
    private ILocator AuxiliaryStaffDimension => page.Locator(Selectors.AuxiliaryStaffDimension);
    private ILocator SchoolWorkforceHeadcountDimension => page.Locator(Selectors.SchoolWorkforceHeadcountDimension);
    private ILocator TotalTeachersTable => page.Locator(Selectors.Table).Nth(1);
    private ILocator Tables => page.Locator(Selectors.Table);
    private ILocator SaveImageSchoolWorkforce => page.Locator(Selectors.SchoolWorkforceSaveAsImage);
    private ILocator CopyImageSchoolWorkforce => page.Locator(Selectors.SchoolWorkforceCopyImage);
    private ILocator ChartByDataTitle(string title) => page.Locator($"[data-title='{title}']");
    private ILocator ChartTableByDataTitle(string title) => ChartByDataTitle(title).Locator("table.govuk-table");
    private ILocator ChartBarByUrn(string chartTitle, string urn) =>
        ChartContainerByTitle(chartTitle).Locator($"rect.chart-cell[data-key='{urn}']");
    private ILocator ChartContainerByTitle(string chartTitle) =>
        page.Locator($".costs-chart-container[data-title=\"{chartTitle}\"]");

    private ILocator DownloadDataButton =>
        page.Locator(Selectors.Button, new PageLocatorOptions
        {
            HasText = "Download page data"
        });

    private ILocator SaveAsImageButtons =>
        page.Locator(Selectors.Button, new PageLocatorOptions
        {
            HasTextRegex = Regexes.SaveAsImageRegex()
        });

    private ILocator CopyImageButtons =>
        page.Locator(Selectors.Button, new PageLocatorOptions
        {
            HasTextRegex = Regexes.CopyImageRegex()
        });

    private ILocator ComparatorSetDetails =>
        page.Locator(Selectors.GovLink,
            new PageLocatorOptions
            {
                HasText = "view the set of similar schools we've chosen"
            });

    private ILocator CustomComparatorLink => page.Locator(Selectors.GovLink,
        new PageLocatorOptions
        {
            HasText = "create or save your own set of schools"
        });

    private ILocator CustomDataLink => page.Locator(Selectors.GovLink,
        new PageLocatorOptions
        {
            HasText = "change the data"
        });

    private ILocator ChartBars => page.Locator(Selectors.ChartBars);
    private ILocator AdditionalDetailsPopUps => page.Locator(Selectors.AdditionalDetailsPopUps);
    private ILocator SchoolLinksInCharts => page.Locator(Selectors.SchoolNamesLinksInCharts);
    private ILocator MissingComparatorSetMessage => page.Locator(Selectors.MissingComparatorSetMessage);
    private ILocator SchoolPerformanceCheckbox(string banding) => page.Locator(Selectors.GovCheckboxLabel,
        new PageLocatorOptions
        {
            HasText = banding
        });
    private ILocator ChartTooltip => page.Locator(Selectors.EnhancementSchoolChartTooltip);
    private ILocator ChartSectionByTitle(string chartTitle) =>
        page.Locator($"section[data-testid='census-category-section']:has(.costs-chart-container[data-title=\"{chartTitle}\"])");
    private ILocator SaveImageControlByTitle(string chartTitle) =>
        ChartSectionByTitle(chartTitle).Locator(".chart-actions .share-button--save");
    private ILocator DisplayAttainment8Checkbox => page.Locator("#DisplayAttainment8");
    private ILocator ProgressBandingCheckboxLabel(string bandingLabel) =>
        page.Locator(".progress-checkboxes .govuk-checkboxes__label", new PageLocatorOptions { HasText = bandingLabel });
    private ILocator CensusOptionsBarApplyButton => page.GetByTestId("census-options-bar-apply");
    private ILocator SectionApplyButtonByTitle(string chartTitle) =>
        ChartSectionByTitle(chartTitle).Locator(".options-form button[type='submit']");

    public async Task IsDisplayed(bool isPartYear = false, bool ssrEnabled = false)
    {
        await PageH1Heading.ShouldBeVisible();

        if (ssrEnabled)
        {
            return;
        }

        if (!isPartYear)
        {
            await ViewAsTableRadio.ShouldBeVisible().ShouldBeChecked(false);
            await ViewAsChartRadio.ShouldBeVisible().ShouldBeChecked();
            await ComparatorSetDetails.ShouldBeVisible();
            await CustomComparatorLink.ShouldBeVisible();
            await CustomDataLink.ShouldBeVisible();
            await DownloadDataButton.ShouldBeVisible();

            await AreSaveAsImageButtonsDisplayed();
            await AreCopyImageButtonsDisplayed(false);
            await AreChartsDisplayed();
            return;
        }

        await MissingComparatorSetMessage.First.ShouldBeVisible();
        await MissingComparatorSetMessage.First.ShouldContainText(
            "There is not enough information available to create a set of similar schools.");
    }

    public async Task VerifyPageLoadedByHeading()
    {
        await PageH1Heading.ShouldBeVisible();
    }

    public async Task ClickSaveAsImage(CensusChartNames chartName)
    {
        var chartToDownload = chartName switch
        {
            CensusChartNames.SchoolWorkforce => SaveImageSchoolWorkforce,
            _ => throw new ArgumentOutOfRangeException(nameof(chartName))
        };

        await chartToDownload.Click();
    }

    public async Task ClickCopyImage(CensusChartNames chartName)
    {
        var chartToCopy = chartName switch
        {
            CensusChartNames.SchoolWorkforce => CopyImageSchoolWorkforce,
            _ => throw new ArgumentOutOfRangeException(nameof(chartName))
        };

        await chartToCopy.Click();
    }

    public async Task SelectDimensionForChart(CensusChartNames chartName, string value)
    {
        await ChartDimensionDropdown(chartName).SelectOption(value);
    }

    public async Task IsDimensionSelectedForChart(CensusChartNames chartName, string value)
    {
        await ChartDimensionDropdown(chartName).ShouldHaveSelectedOption(value);
    }

    public async Task ClickViewAsTable()
    {
        await ViewAsTableRadio.Click();
    }

    public async Task ClickViewAsChart()
    {
        await ViewAsChartRadio.Click();
    }

    public async Task AreTableHeadersForChartDisplayed(CensusChartNames chartName, string[] expected)
    {
        await page.WaitForRequestFinishedAsync();

        var table = chartName switch
        {
            CensusChartNames.TotalNumberOfTeacher => TotalTeachersTable,
            _ => throw new ArgumentOutOfRangeException(nameof(chartName))
        };

        await table.ShouldHaveTableHeaders(expected);
    }

    public async Task AreTablesDisplayed()
    {
        var tables = await Tables.AllAsync();
        Assert.Equal(8, tables.Count);
        await tables.ShouldBeVisible();
    }

    public async Task ClickDimension(CensusChartNames chartName)
    {
        await ChartDimensionDropdown(chartName).Click();
    }

    public async Task AreSaveAsImageButtonsDisplayed(bool isVisible = true)
    {
        var buttons = await SaveAsImageButtons.AllAsync();
        if (isVisible)
        {
            Assert.Equal(8, buttons.Count);
            await buttons.ShouldBeVisible();
        }
        else
        {
            Assert.Empty(buttons);
            await buttons.ShouldNotBeVisible();
        }
    }

    public async Task AreCopyImageButtonsDisplayed(bool isVisible = true)
    {
        var buttons = await CopyImageButtons.AllAsync();
        if (isVisible)
        {
            Assert.Equal(8, buttons.Count);
            await buttons.ShouldBeVisible();
        }
        else
        {
            Assert.Empty(buttons);
            await buttons.ShouldNotBeVisible();
        }
    }

    public async Task AreChartsDisplayed()
    {
        var charts = await Charts.AllAsync();
        Assert.Equal(8, charts.Count);
        await charts.ShouldBeVisible();
    }

    public async Task HasDimensionValuesForChart(CensusChartNames chartName, string[] expected)
    {
        const string exp = "(select) => Array.from(select.options).map(option => option.label)";
        var dropdown = ChartDimensionDropdown(chartName);
        var actual = await dropdown.EvaluateAsync<string[]>(exp);

        Assert.Equal(expected, actual);
    }

    public async Task ClickComparatorSetDetails()
    {
        await ComparatorSetDetails.Click();
    }

    public async Task IsSchoolDetailsPopUpVisible()
    {
        await AdditionalDetailsPopUps.First.ShouldBeVisible();
    }

    public async Task HoverOnGraphBar()
    {
        await ChartBars.First.HoverAsync();
    }

    public async Task<HomePage> ClickSchoolName()
    {
        await SchoolLinksInCharts.First.Click();
        return new HomePage(page);
    }

    public async Task AreComparisonChartsAndTablesDisplayed(bool displayed = true)
    {
        var locator = page.Locator(Selectors.ComparisonChartsAndTables);
        if (displayed)
        {
            await locator.ShouldBeVisible();
        }
        else
        {
            await locator.ShouldNotBeVisible();
        }
    }

    public async Task ClickDownloadDataButton()
    {
        await DownloadDataButton.Click();
    }

    public async Task IsTableDataForChartDisplayed(string chartName, List<List<string>> expectedData)
    {
        var table = ChartTableByDataTitle(chartName);
        await table.ShouldBeVisible();
        await table.ShouldHaveTableContent(expectedData, true);
    }

    public async Task ClickSchoolPerformanceCheckbox(string banding)
    {
        var checkbox = SchoolPerformanceCheckbox(banding);
        await checkbox.ShouldBeVisible();
        await checkbox.Click();
    }

    public async Task HoverOnChartBar(string chartTitle, string urn)
    {
        await ChartBarByUrn(chartTitle, urn).First.HoverAsync();
    }

    public async Task ApplyTop5Attainment8()
    {
        await DisplayAttainment8Checkbox.CheckAsync();
        await CensusOptionsBarApplyButton.ClickAsync();
        await page.WaitForLoadStateAsync(LoadState.NetworkIdle);
    }

    public async Task ApplyProgress8Banding(string bandingLabel)
    {
        await ProgressBandingCheckboxLabel(bandingLabel).ClickAsync();
        await CensusOptionsBarApplyButton.ClickAsync();
        await page.WaitForLoadStateAsync(LoadState.NetworkIdle);
    }

    public async Task FocusCensusOptionsApplyButton()
    {
        await CensusOptionsBarApplyButton.FocusAsync();
    }

    public async Task PressTab()
    {
        await page.Keyboard.PressAsync("Tab");
    }

    public async Task ClickImageSaveControl(string chartTitle)
    {
        await SaveImageControlByTitle(chartTitle).ClickAsync();
    }

    public async Task IsCensusTooltipVisible()
    {
        await ChartTooltip.ShouldBeVisible();
    }

    public async Task IsTableDataForTooltipDisplayed(List<List<string>> expectedData)
    {
        await IsCensusTooltipVisible();
        var table = ChartTooltip.Locator("table");
        await table.ShouldBeVisible();
        await table.ShouldHaveTableContent(expectedData, true);
    }

    public async Task FocusSectionApplyButton(string chartTitle)
    {
        await SectionApplyButtonByTitle(chartTitle).FocusAsync();
    }

    private ILocator ChartDimensionDropdown(CensusChartNames chartName)
    {
        var chart = chartName switch
        {
            CensusChartNames.SchoolWorkforce => SchoolWorkforceDimension,
            CensusChartNames.TotalNumberOfTeacher => TotalNumberOfTeacherDimension,
            CensusChartNames.SeniorLeadership => SeniorLeadershipDimension,
            CensusChartNames.TeachingAssistant => TeachingAssistantDimension,
            CensusChartNames.NonClassRoomSupportStaff => NonClassRoomSupportStaffDimension,
            CensusChartNames.AuxiliaryStaff => AuxiliaryStaffDimension,
            CensusChartNames.SchoolWorkforceHeadcount => SchoolWorkforceHeadcountDimension,
            _ => throw new ArgumentOutOfRangeException(nameof(chartName))
        };

        return chart;
    }
}
