using Web.A11yTests.Drivers;
using Xunit;
using Xunit.Abstractions;

namespace Web.A11yTests.Pages.Schools.Risks;

[Trait("Category", "LocalAuthorityRisksEnabled")]
public class WhenViewingRisksHistory(
    ITestOutputHelper testOutputHelper,
    WebDriver webDriver)
    : AuthPageBase(testOutputHelper, webDriver)
{
    protected override string PageUrl => $"/local-authority/{TestOrganisations.LocalAuthorityCode}/risks/school/{TestOrganisations.LocalAuthoritySchool}/history";

    [Fact]
    public async Task ThenThereAreNoAccessibilityIssuesAcrossKeyInteractions()
    {
        await GoToPage();
        await EvaluatePage();

        await Page.Locator("#view-Table").CheckAsync();
        await Page.Locator("button:has-text(\"Apply\")").ClickAsync();
        await EvaluatePage();
    }
}
