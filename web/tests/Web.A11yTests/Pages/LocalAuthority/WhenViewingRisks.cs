using Web.A11yTests.Drivers;
using Xunit;
using Xunit.Abstractions;

namespace Web.A11yTests.Pages.LocalAuthority;

[Trait("Category", "LocalAuthorityRisksEnabled")]
public class WhenViewingLocalAuthorityRisks(
    ITestOutputHelper testOutputHelper,
    WebDriver webDriver)
    : AuthPageBase(testOutputHelper, webDriver)
{
    protected override string PageUrl => $"/local-authority/{TestOrganisations.LocalAuthorityCode}/risks";

    [Fact]
    public async Task ThenThereAreNoAccessibilityIssuesAcrossKeyInteractions()
    {
        await GoToPage();
        await EvaluatePage();

        await Page.Locator("#SelectedPhaseOption").SelectOptionAsync("Primary");
        await Page.Locator("button:has-text(\"Apply\")").ClickAsync();
        await EvaluatePage();

        await Page.Locator("th:has-text(\"URN\") button").ClickAsync();
        await EvaluatePage();
    }
}
