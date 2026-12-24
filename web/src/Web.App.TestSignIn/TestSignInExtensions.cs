using System.Security.Claims;
using Microsoft.AspNetCore.Authentication.Cookies;

namespace Web.App.TestSignIn;

public static class TestSignInExtensions
{
    // Matches OpenIdConnectScheme so the application's existing challenge/sign-out calls resolve here.
    private const string OpenIdConnectScheme = "OpenIdConnect";

    /// <summary>
    ///     Registers the test sign-in handler in place of DfE Sign-in. Uses the same scheme names and cookie as the real
    ///     flow so the rest of the application is unaware of the substitution.
    /// </summary>
    /// <param name="services">The service collection.</param>
    /// <param name="createPrincipal">Builds the signed-in principal for a test organisation, as the real sign-in flow would.</param>
    /// <param name="isDevelopment">Relaxes cookie security for local http hosting.</param>
    public static IServiceCollection AddTestSignIn(
        this IServiceCollection services,
        Func<HttpContext, TestIdentity, Task<ClaimsPrincipal>> createPrincipal,
        bool isDevelopment = false)
    {
        services
            .AddAuthentication(options =>
            {
                options.DefaultSignInScheme = CookieAuthenticationDefaults.AuthenticationScheme;
                options.DefaultAuthenticateScheme = CookieAuthenticationDefaults.AuthenticationScheme;
                options.DefaultChallengeScheme = OpenIdConnectScheme;
            })
            .AddCookie(options =>
            {
                options.Cookie.Name = "dsi-education-benchmarking";
                options.ExpireTimeSpan = TimeSpan.FromHours(1);
                options.SlidingExpiration = true;
                options.Cookie.SameSite = SameSiteMode.Lax;
                options.Cookie.SecurePolicy = isDevelopment ? CookieSecurePolicy.SameAsRequest : CookieSecurePolicy.Always;
                options.Events = new CookieAuthenticationEvents
                {
                    OnRedirectToAccessDenied = context =>
                    {
                        context.Response.StatusCode = 403;
                        return Task.CompletedTask;
                    }
                };
            })
            .AddScheme<TestSignInSchemeOptions, TestSignInHandler>(OpenIdConnectScheme, options =>
            {
                options.CreatePrincipal = createPrincipal;
            });

        return services;
    }
}
