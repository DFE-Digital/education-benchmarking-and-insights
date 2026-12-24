using System.Security.Claims;
using Microsoft.AspNetCore.Authentication.Cookies;

namespace Web.App.TestSignIn;

public static class TestSignInExtensions
{
    private const string OpenIdConnectScheme = "OpenIdConnect";

    /// <summary>
    ///     Registers the test sign-in handler in place of DfE Sign-in. Uses the same scheme names and cookie as the real
    ///     flow so the rest of the application is unaware of the substitution.
    /// </summary>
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
