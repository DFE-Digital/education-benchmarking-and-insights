using Web.A11yTests.Drivers;
using Xunit;
using Xunit.Abstractions;

namespace Web.A11yTests.Pages.Schools.Risks;

[Trait("Category", "LocalAuthorityRisksEnabled")]
public class WhenViewingRisks(
    ITestOutputHelper testOutputHelper,
    WebDriver webDriver)
    : AuthPageBase(testOutputHelper, webDriver)
{
    protected override string PageUrl => $"/local-authority/{TestOrganisations.LocalAuthorityCode}/risks/school/{TestOrganisations.LocalAuthoritySchool}";

    [Fact(Skip = "Test schools have no risk indicator data in the shared test environment")]
    public async Task ThenThereAreNoAccessibility()
    {
        await GoToPage();
        await EvaluatePage();
    }
}
