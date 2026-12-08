using Microsoft.Playwright;
using Web.E2ETests.Drivers;
using Web.E2ETests.Pages.School;
using Xunit;

namespace Web.E2ETests.Steps.School;

[Binding]
[Scope(Feature = "School benchmark pupil and workforce data")]
public class BenchmarkCensusSteps(PageDriver driver)
{
    private BenchmarkCensusPage? _censusPage;
    private IDownload? _download;
    private HomePage? _schoolHomePage;

    [Given("I am on census page for school with URN '(.*)'")]
    public async Task GivenIAmOnCensusPageForSchoolWithUrn(string urn)
    {
        _censusPage = await LoadCensusPageForSchoolWithUrn(urn);
        await _censusPage.IsDisplayed();
    }

    [Given("I am on census page for part year school with URN '(.*)'")]
    public async Task GivenIAmOnCensusPageForPartYearSchoolWithUrn(string urn)
    {
        _censusPage = await LoadCensusPageForSchoolWithUrn(urn);
        await _censusPage.IsDisplayed(true);
    }

    [When("I click on save as image for '(.*)'")]
    public async Task WhenIClickOnSaveAsImageFor(string chartName)
    {
        Assert.NotNull(_censusPage);
        var page = await driver.Current;
        _download = await page.RunAndWaitForDownloadAsync(() => _censusPage.ClickSaveAsImage(ChartNameFromFriendlyName(chartName)));
    }

    [Then("the '(.*)' chart image is downloaded")]
    public void ThenTheChartImageIsDownloaded(string chartName)
    {
        Assert.NotNull(_censusPage);
        ChartDownloaded(chartName);
    }

    [When("I click on copy image for '(.*)'")]
    public async Task WhenIClickOnCopyImageFor(string chartName)
    {
        Assert.NotNull(_censusPage);
        await _censusPage.ClickCopyImage(ChartNameFromFriendlyName(chartName));
    }

    [Then("the '(.*)' chart image is copied")]
    public async Task ThenTheChartImageIsCopied(string chartName)
    {
        Assert.NotNull(_censusPage);
        await ChartCopied(chartName);
    }

    [When("I change '(.*)' dimension to '(.*)'")]
    public async Task WhenIChangeDimensionTo(string chartName, string value)
    {
        Assert.NotNull(_censusPage);
        await _censusPage.SelectDimensionForChart(ChartNameFromFriendlyName(chartName), value);
    }

    [Then("the '(.*)' dimension is '(.*)'")]
    public async Task ThenTheDimensionIs(string chartName, string value)
    {
        Assert.NotNull(_censusPage);
        await _censusPage.IsDimensionSelectedForChart(ChartNameFromFriendlyName(chartName), value);
    }

    [Then("the following headers are displayed for '(.*)'")]
    public async Task ThenTheFollowingHeadersAreDisplayedFor(string chartName, Table table)
    {
        Assert.NotNull(_censusPage);
        await _censusPage.AreTableHeadersForChartDisplayed(ChartNameFromFriendlyName(chartName), table.Header.ToArray());
    }

    [Then("the table view is showing")]
    private async Task ThenTheTableViewIsShowing()
    {
        Assert.NotNull(_censusPage);
        await _censusPage.AreTablesDisplayed();
    }

    [Then("save as image buttons are hidden")]
    public async Task ThenSaveAsImageButtonsAreHidden()
    {
        Assert.NotNull(_censusPage);
        await _censusPage.AreSaveAsImageButtonsDisplayed(false);
    }

    [Then("copy image buttons are hidden")]
    public async Task ThenCopyImageButtonsAreHidden()
    {
        Assert.NotNull(_censusPage);
        await _censusPage.AreCopyImageButtonsDisplayed(false);
    }

    [Given("table view is selected")]
    [When("I click on view as table")]
    public async Task GivenTableViewIsSelected()
    {
        Assert.NotNull(_censusPage);
        await _censusPage.ClickViewAsTable();
    }

    [When("I click on view as chart")]
    private async Task WhenIClickOnViewAsChart()
    {
        Assert.NotNull(_censusPage);
        await _censusPage.ClickViewAsChart();
    }

    [Then("chart view is showing")]
    public async Task ThenChartViewIsShowing()
    {
        Assert.NotNull(_censusPage);
        await _censusPage.AreChartsDisplayed();
    }

    [Then("save as image buttons are displayed")]
    public async Task ThenSaveAsImageButtonsAreDisplayed()
    {
        Assert.NotNull(_censusPage);
        await _censusPage.AreSaveAsImageButtonsDisplayed();
    }

    [Then("copy image buttons are displayed")]
    public async Task ThenCopyImageButtonsAreDisplayed()
    {
        Assert.NotNull(_censusPage);
        await _censusPage.AreCopyImageButtonsDisplayed();
    }

    [When("I click the dimension for '(.*)'")]
    private async Task WhenIClickTheDimensionFor(string chartName)
    {
        Assert.NotNull(_censusPage);
        await _censusPage.ClickDimension(ChartNameFromFriendlyName(chartName));
    }

    [Then("the dimension has '(.*)' for '(.*)'")]
    public async Task ThenTheDimensionHasFor(string[] options, string chartName)
    {
        Assert.NotNull(_censusPage);
        await _censusPage.HasDimensionValuesForChart(ChartNameFromFriendlyName(chartName), options);
    }

    [Then("the benchmarking charts are not displayed")]
    public async Task ThenTheBenchmarkingChartsAreNotDisplayed()
    {
        Assert.NotNull(_censusPage);
        await _censusPage.AreComparisonChartsAndTablesDisplayed(false);
    }

    [When("I click on download data")]
    public async Task WhenIClickOnDownloadData()
    {
        Assert.NotNull(_censusPage);
        var page = await driver.Current;
        _download = await page.RunAndWaitForDownloadAsync(() => _censusPage.ClickDownloadDataButton());
    }

    [When("I click '(.*)' school performance")]
    public async Task WhenIClickSchoolPerformance(string banding)
    {
        Assert.NotNull(_censusPage);
        await _censusPage.ClickSchoolPerformanceCheckbox(banding);
    }

    [Then("the file '(.*)' is downloaded")]
    public void ThenTheFileIsDownloaded(string fileName)
    {
        Assert.NotNull(_censusPage);
        Assert.NotNull(_download);
        var downloadedFilePath = _download.SuggestedFilename;
        Assert.Equal(fileName, downloadedFilePath);
    }

    [StepArgumentTransformation]
    public static string[] TransformTDropdownOptionsToListOfStrings(string commaSeperatedList)
    {
        return commaSeperatedList.Split(',').Select(option => option.Trim()).ToArray();
    }

    private async Task<BenchmarkCensusPage> LoadCensusPageForSchoolWithUrn(string urn)
    {
        var url = BenchmarkCensusUrl(urn);
        var page = await driver.Current;
        await page.GotoAndWaitForLoadAsync(url);

        await driver.WaitForPendingRequests(500);

        return new BenchmarkCensusPage(page);
    }

    private void ChartDownloaded(string chartName)
    {
        Assert.NotNull(_download);
        var downloadedFileName = ChartNameFromFriendlyName(chartName) switch
        {
            CensusChartNames.SchoolWorkforce => "school-workforce-full-time-equivalent",
            _ => throw new ArgumentOutOfRangeException(nameof(chartName))
        };

        var downloadedFilePath = _download.SuggestedFilename;
        Assert.Equal($"{downloadedFileName}.png", downloadedFilePath);
    }

    private async Task ChartCopied(string chartName)
    {
        const string exp = "navigator.clipboard.read()";
        var page = await driver.Current;
        var actual = await page.EvaluateAsync<object[]>(exp);
        Assert.NotNull(actual);
        Assert.Single(actual);
    }

    private static CensusChartNames ChartNameFromFriendlyName(string chartName)
    {
        return chartName switch
        {
            "school workforce" => CensusChartNames.SchoolWorkforce,
            "total number of teachers" => CensusChartNames.TotalNumberOfTeacher,
            "senior leadership" => CensusChartNames.SeniorLeadership,
            "teaching assistant" => CensusChartNames.TeachingAssistant,
            "non class room support staff" => CensusChartNames.NonClassRoomSupportStaff,
            "auxiliary staff" => CensusChartNames.AuxiliaryStaff,
            "school workforce headcount" => CensusChartNames.SchoolWorkforceHeadcount,
            _ => throw new ArgumentOutOfRangeException(nameof(chartName))
        };
    }


    [Then(@"additional information is displayed")]
    public async Task ThenAdditionalInformationIsDisplayed()
    {
        Assert.NotNull(_censusPage);
        await _censusPage.IsSchoolDetailsPopUpVisible();
    }

    [When("I hover over a chart bar")]
    public async Task WhenIHoverOverChartBar()
    {
        Assert.NotNull(_censusPage);
        await _censusPage.HoverOnGraphBar();
    }

    [When("I select the school name on the chart")]
    public async Task WhenISelectTheSchoolNameOnTheChart()
    {
        Assert.NotNull(_censusPage);
        _schoolHomePage = await _censusPage.ClickSchoolName();
    }

    [Then("I am navigated to selected school home page")]
    public async Task ThenIAmNavigatedToSelectedSchoolHomePage()
    {
        Assert.NotNull(_schoolHomePage);
        await _schoolHomePage.IsDisplayed();
    }

    [Then("the following is shown for '(.*)'")]
    public async Task ThenTheFollowingIsShownFor(string chartName, Table table)
    {
        var expected = GetExpectedTableData(table);
        Assert.NotNull(_censusPage);
        await _censusPage.IsTableDataForChartDisplayed(chartName, expected);
    }

    [Given("I am on the server-side rendered charts version of the census page for school with URN '(.*)'")]
    public async Task GivenIAmOnTheServerSideRenderedChartsVersionOfTheCensusPageForSchoolWithURN(string urn)
    {
        _censusPage = await LoadCensusPageForSchoolWithUrn(urn);
        await _censusPage.IsDisplayed(ssrEnabled: true);
    }

    [When("I hover on a bar for the school with urn '(.*)' in the '(.*)' census chart")]
    public async Task WhenIHoverOnABarForTheSchoolWithUrnInTheCensusChart(string urn, string chartTitle)
    {
        Assert.NotNull(_censusPage);
        await _censusPage.HoverOnChartBar(chartTitle, urn);
    }

    [When("I apply Top 5 Attainment 8 on census page")]
    public async Task WhenIApplyTop5Attainment8OnCensusPage()
    {
        Assert.NotNull(_censusPage);
        await _censusPage.ApplyTop5Attainment8();
    }

    [When("I apply Progress 8 banding '(.*)' on census page")]
    public async Task WhenIApplyProgress8BandingOnCensusPage(string bandingLabel)
    {
        Assert.NotNull(_censusPage);
        await _censusPage.ApplyProgress8Banding(bandingLabel);
    }

    [Given("focus is on the apply button for the '(.*)' census chart")]
    public async Task GivenFocusIsOnTheApplyButtonForTheCensusChart(string chartTitle)
    {
        Assert.NotNull(_censusPage);
        await _censusPage.FocusSectionApplyButton(chartTitle);
    }

    [When("I press tab to select the next school in a chart")]
    public async Task WhenIPressTabToSelectTheNextSchoolInAChart()
    {
        Assert.NotNull(_censusPage);
        await _censusPage.PressTab();
    }

    [When("I click on save as image for the '(.*)' chart")]
    public async Task WhenIClickOnSaveAsImageForTheChart(string chartTitle)
    {
        Assert.NotNull(_censusPage);
        var page = await driver.Current;
        _download = await page.RunAndWaitForDownloadAsync(() => _censusPage.ClickImageSaveControl(chartTitle));
    }

    [Then("additional census information is displayed")]
    public async Task ThenAdditionalCensusInformationIsDisplayed()
    {
        Assert.NotNull(_censusPage);
        await _censusPage.IsCensusTooltipVisible();
    }

    [Then("additional census information contains")]
    public async Task ThenAdditionalCensusInformationContains(DataTable table)
    {
        var expected = GetExpectedTableData(table);
        Assert.NotNull(_censusPage);
        await _censusPage.IsTableDataForTooltipDisplayed(expected);
    }

    [Then("the '(.*)' census chart file is downloaded")]
    public void ThenTheCensusChartFileIsDownloaded(string expectedFileName)
    {
        Assert.NotNull(_download);
        Assert.Equal(expectedFileName, _download.SuggestedFilename);
    }

    private static string BenchmarkCensusUrl(string urn) => $"{TestConfiguration.ServiceUrl}/school/{urn}/census";

    private static List<List<string>> GetExpectedTableData(Table table)
    {
        var expected = new List<List<string>>();
        var headers = table.Header.ToList();
        expected.Add(headers);
        expected.AddRange(table.Rows.Select(row => row.Select(cell => cell.Value).ToList()));

        return expected;
    }
}
