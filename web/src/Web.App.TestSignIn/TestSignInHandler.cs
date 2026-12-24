using System.Net;
using System.Text.Encodings.Web;
using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Authentication.Cookies;
using Microsoft.Extensions.Options;

namespace Web.App.TestSignIn;

/// <summary>
///     Stands in for the DfE Sign-in OpenID Connect handler in automated test environments. A challenge signs the
///     user in immediately as the test organisation selected via the <see cref="IdentityCookieName" /> cookie (or the
///     <see cref="IdentityQueryName" /> query string value), bypassing the external sign-in journey.
/// </summary>
public class TestSignInHandler(
    IOptionsMonitor<TestSignInSchemeOptions> options,
    ILoggerFactory logger,
    UrlEncoder encoder)
    : AuthenticationHandler<TestSignInSchemeOptions>(options, logger, encoder), IAuthenticationSignOutHandler
{
    public const string IdentityCookieName = "e2e-sign-in-organisation";
    public const string IdentityQueryName = "organisation";

    public Task SignOutAsync(AuthenticationProperties? properties)
    {
        Response.Cookies.Delete(IdentityCookieName);
        RedirectToLocal(properties?.RedirectUri);
        return Task.CompletedTask;
    }

    protected override Task<AuthenticateResult> HandleAuthenticateAsync() => Task.FromResult(AuthenticateResult.NoResult());

    protected override async Task HandleChallengeAsync(AuthenticationProperties properties)
    {
        var createPrincipal = Options.CreatePrincipal ?? throw new InvalidOperationException("Principal factory not configured");

        var label = Request.Query[IdentityQueryName].FirstOrDefault() ?? Request.Cookies[IdentityCookieName];
        if (string.IsNullOrWhiteSpace(label))
        {
            await WriteSignInPage();
            return;
        }

        var identity = TestIdentities.Find(label);
        if (identity == null)
        {
            Response.StatusCode = StatusCodes.Status400BadRequest;
            await Response.WriteAsync($"Unknown test organisation '{WebUtility.HtmlEncode(label)}'");
            return;
        }

        var principal = await createPrincipal(Context, identity);
        await Context.SignInAsync(CookieAuthenticationDefaults.AuthenticationScheme, principal);

        Logger.LogWarning("Test sign-in: signed in as {Organisation}", identity.Key);

        RedirectToLocal(properties.RedirectUri);
    }

    private void RedirectToLocal(string? redirectUri) =>
        Response.Redirect(!string.IsNullOrEmpty(redirectUri) && Uri.IsWellFormedUriString(redirectUri, UriKind.Relative) && !redirectUri.StartsWith("//")
            ? redirectUri
            : "/");

    private async Task WriteSignInPage()
    {
        Response.ContentType = "text/html; charset=utf-8";
        await Response.WriteAsync("<!DOCTYPE html><html lang=\"en\"><head><title>Sign-in</title></head><body><h1>Sign-in</h1><p>No test organisation selected.</p></body></html>");
    }
}
