using Web.A11yTests.Drivers;
using Xunit;
using Xunit.Abstractions;

namespace Web.A11yTests.Pages.Schools;

public class WhenViewingBenchmarkCensusData(
    ITestOutputHelper testOutputHelper,
    WebDriver webDriver)
    : PageBase(testOutputHelper, webDriver)
{
    protected override string PageUrl => $"/school/{TestConfiguration.School}/census";

    [Theory]
    [InlineData("table")]
    [InlineData("chart")]
    [Trait("Category", "SchoolCensusSsrChartsDisabled")]
    public async Task ThenThereAreNoAccessibilityIssues(string mode)
    {
        await GoToPage();
        await Page.Locator($"#mode-{mode}").ClickAsync();
        await EvaluatePage();
    }

    [Fact]
    [Trait("Category", "SchoolCensusSsrChartsEnabled")]
    public async Task ThenThereAreNoAccessibilityIssuesSsr()
    {
        await GoToPage();
        await EvaluatePage();

        await Page.Locator("#view-Table").ClickAsync();
        await Page.GetByTestId("census-options-bar-apply").ClickAsync();

        await EvaluatePage();
    }
}

