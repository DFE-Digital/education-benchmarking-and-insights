using Microsoft.Playwright;
using Web.E2ETests.Drivers;
using Web.E2ETests.Pages;

namespace Web.E2ETests.Steps;

[Binding]
public class SignInSteps(PageDriver driver)
{
    // Identity selection read by the application's test sign-in handler (E2E_TEST_SIGN_IN), which replaces DfE Sign-in.
    private const string TestSignInIdentityCookie = "e2e-sign-in-organisation";

    [Given("I have signed in with organisation '(.*)'")]
    public async Task GivenIHaveSignedInWithOrganisation(string organisation)
    {
        await SignInWithOrganisation(organisation);
    }

    [Given("I am on the service home")]
    public async Task GivenIAmOnTheServiceHome()
    {
        var page = await driver.Current;
        await page.GotoAndWaitForLoadAsync(TestConfiguration.ServiceUrl);

        var homePage = new HomePage(page);
        await homePage.IsDisplayed();
    }

    [Given("I am not logged in")]
    public async Task GivenIAmNotLoggedIn()
    {
        await SignOut();
    }

    [Then("I should be redirected to the sign-in page")]
    public async Task ThenIShouldBeRedirectedToTheSignInPage()
    {
        var page = await driver.Current;
        await page.Locator("H1").ShouldContainText("Sign-in");
    }

    private async Task SignInWithOrganisation(string organisation)
    {
        var page = await driver.Current;

        if (await page.IsSignedIn())
        {
            return;
        }

        await page.Context.AddCookiesAsync([
            new Cookie
            {
                Name = TestSignInIdentityCookie,
                Value = Uri.EscapeDataString(organisation),
                Url = TestConfiguration.ServiceUrl
            }
        ]);

        await page.SignInLink().ClickAsync();

        await page.SignOutLink().ShouldBeVisible();
    }

    private async Task SignOut()
    {
        var page = await driver.Current;

        if (await page.SignOutLink().IsVisibleAsync())
        {
            await page.SignOutLink().ClickAsync();
            await page.WaitForURLAsync($"{TestConfiguration.ServiceUrl}/");
        }
    }
}
