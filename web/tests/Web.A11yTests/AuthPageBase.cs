using System.Net;
using Microsoft.Playwright;
using Web.A11yTests.Drivers;
using Xunit.Abstractions;

namespace Web.A11yTests;

public abstract class AuthPageBase(ITestOutputHelper testOutputHelper, WebDriver webDriver) : PageBase(testOutputHelper, webDriver)
{
    private const string TestSignInIdentityCookie = "e2e-sign-in-organisation";
    private const string SignInLink = ".govuk-service-navigation a.app-signin:text-is('Sign in')";
    private const string SignOutLink = ".govuk-service-navigation a.app-signin:text-is('Sign out')";

    private readonly WebDriver _webDriver = webDriver;

    protected virtual string Organisation => TestOrganisations.ForPageUrl(PageUrl);

    protected override async Task GoToPage(HttpStatusCode statusCode = HttpStatusCode.OK, IPage? basePage = null)
    {
        var page = await _webDriver.GetPage(ServiceUrl, HttpStatusCode.OK);
        await page.Context.AddCookiesAsync([
            new Microsoft.Playwright.Cookie
            {
                Name = TestSignInIdentityCookie,
                Value = Uri.EscapeDataString(Organisation),
                Url = ServiceUrl
            }
        ]);
        await page.Locator(SignInLink).ClickAsync();
        await page.Locator(SignOutLink).WaitForAsync();
        await base.GoToPage(statusCode, page);
    }
}
