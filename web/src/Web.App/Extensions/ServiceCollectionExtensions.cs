using System.Security.Claims;
using FluentValidation;
using IdentityModel.Client;
using Markdig;
using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Authentication.Cookies;
using Microsoft.AspNetCore.Authentication.OpenIdConnect;
using Microsoft.AspNetCore.Mvc.Infrastructure;
using Microsoft.Extensions.Options;
using Microsoft.IdentityModel.Protocols.OpenIdConnect;
using Microsoft.IdentityModel.Tokens;
using Web.App.ActionResults;
using Web.App.Builders;
using Web.App.Identity;
using Web.App.Identity.Models;
using Web.App.Infrastructure.Apis;
using Web.App.Infrastructure.Apis.Benchmark;
using Web.App.Infrastructure.Apis.Content;
using Web.App.Infrastructure.Apis.Establishment;
using Web.App.Infrastructure.Apis.Insight;
using Web.App.Infrastructure.Apis.LocalAuthorityFinances;
using Web.App.Infrastructure.Apis.NonFinancial;
using Web.App.Infrastructure.WebAssets;
using Web.App.Middleware.Markdown;
using Web.App.Services;
using Web.App.Telemetry;
using Web.App.TestSignIn;
using Web.App.Validators;
using Web.App.ViewModels;
using Newtonsoft.Json;
using Serilog;
using Westwind.AspNetCore.Markdown;
using UriBuilder = Web.App.Builders.UriBuilder;

namespace Web.App.Extensions;

public static class ServiceCollectionExtensions
{
    private const string WebAssetsConfigSectionPath = "WebAssets";
    private const string UrisConfigSectionPath = "Uris";
    private const string AutomatedTestEnvironment = "automated-test";
    private const string ProductionDfeSignInHost = "oidc.signin.education.gov.uk";

    public static IServiceCollection AddDfeSignIn(this IServiceCollection services,
        Action<DfeSignInOptions>? optionCfg = null)
    {
        var opts = new DfeSignInOptions();
        optionCfg?.Invoke(opts);

        services
            .AddAntiForgery(opts.IsDevelopment)
            .AddAuthentication(options =>
            {
                options.DefaultSignInScheme = CookieAuthenticationDefaults.AuthenticationScheme;
                options.DefaultAuthenticateScheme = CookieAuthenticationDefaults.AuthenticationScheme;
                options.DefaultChallengeScheme = OpenIdConnectDefaults.AuthenticationScheme;
            })
            .AddDfeSignInCookie(opts)
            .AddDfeSignInOpenIdConnect(opts);

        return services;
    }

    /// <summary>
    ///     Replaces DfE Sign-in with the test sign-in handler (automated test environments only). The principal is built
    ///     exactly as in the DfE Sign-in token validated event: organisation claim, then claims identified for it.
    /// </summary>
    public static IServiceCollection AddE2ETestSignIn(this IServiceCollection services,
        DfeSignInSettings dfeSignInSettings, string? deployedEnvironment, bool isDevelopment)
    {
        if (!isDevelopment && !string.Equals(deployedEnvironment, AutomatedTestEnvironment, StringComparison.OrdinalIgnoreCase))
        {
            throw new InvalidOperationException(
                $"{EnvironmentVariables.E2ETestSignIn} can only be enabled in the Development environment or when {EnvironmentVariables.DeployedEnvironment} is {AutomatedTestEnvironment}");
        }

        if (Uri.TryCreate(dfeSignInSettings.MetadataAddress, UriKind.Absolute, out var metadata) &&
            string.Equals(metadata.Host, ProductionDfeSignInHost, StringComparison.OrdinalIgnoreCase))
        {
            throw new InvalidOperationException(
                $"{EnvironmentVariables.E2ETestSignIn} must not be enabled when configured for the production DfE Sign-in");
        }

        Log.Logger.Warning("{Setting} is enabled: DfE Sign-in is replaced by test sign-in", EnvironmentVariables.E2ETestSignIn);

        services.AddAntiForgery(isDevelopment);
        return services.AddTestSignIn(async (context, identity) =>
        {
            var organisation = new Organisation
            {
                Id = identity.OrganisationId,
                Name = identity.Name,
                Category = new OrganisationItem { Id = identity.CategoryId, Name = identity.CategoryName },
                URN = identity.Urn,
                EstablishmentNumber = identity.EstablishmentNumber,
                CompanyRegistrationNumber = identity.CompanyRegistrationNumber
            };

            var claims = new List<Claim>
            {
                new("sub", identity.UserId.ToString()),
                new(ClaimTypes.NameIdentifier, identity.UserId.ToString()),
                new(ClaimTypes.Email, identity.Email),
                new(ClaimNames.Email, identity.Email),
                new(ClaimNames.GivenName, "E2E"),
                new(ClaimNames.FamilyName, identity.Key),
                new("name", $"E2E {identity.Key}"),
                new(ClaimNames.Organisation, JsonConvert.SerializeObject(organisation))
            };

            var principal = new ClaimsPrincipal(new ClaimsIdentity(claims, "TestSignIn", "name", ClaimTypes.Role));

            var service = context.RequestServices.GetRequiredService<IClaimsIdentifierService>();
            var (schools, trusts, localAuthorities) = await service.IdentifyValidClaims(organisation);

            return principal.ApplyClaims(null, schools, trusts, localAuthorities);
        }, isDevelopment);
    }

    public static IServiceCollection AddBenchmarkApi(this IServiceCollection services)
    {
        const string section = "Apis:Benchmark";

        services.AddHttpClient<IFinancialPlanApi, FinancialPlanApi>().Configure<FinancialPlanApi>(section);
        services.AddHttpClient<ICustomDataApi, CustomDataApi>().Configure<CustomDataApi>(section);
        services.AddHttpClient<IComparatorSetApi, ComparatorSetApi>().Configure<ComparatorSetApi>(section);
        services.AddHttpClient<IUserDataApi, UserDataApi>().Configure<UserDataApi>(section);
        services.AddHttpClient<IHealthApi, HealthApi>(section).Configure<HealthApi>(section);

        return services;
    }

    public static IServiceCollection AddInsightApi(this IServiceCollection services)
    {
        const string section = "Apis:Insight";

        services.AddHttpClient<ICensusApi, CensusApi>().Configure<CensusApi>(section);
        services.AddHttpClient<IIncomeApi, IncomeApi>().Configure<IncomeApi>(section);
        services.AddHttpClient<IBalanceApi, BalanceApi>().Configure<BalanceApi>(section);
        services.AddHttpClient<IExpenditureApi, ExpenditureApi>().Configure<ExpenditureApi>(section);
        services.AddHttpClient<IBudgetForecastApi, BudgetForecastApi>().Configure<BudgetForecastApi>(section);
        services.AddHttpClient<IHealthApi, HealthApi>(section).Configure<HealthApi>(section);

        return services;
    }

    public static IServiceCollection AddLocalAuthorityApi(this IServiceCollection services)
    {
        const string section = "Apis:LocalAuthority";

        services.AddHttpClient<IHealthApi, HealthApi>(section).Configure<HealthApi>(section);
        services.AddHttpClient<ILocalAuthorityApi, LocalAuthorityApi>().Configure<LocalAuthorityApi>(section);

        return services;
    }

    public static IServiceCollection AddSchoolApi(this IServiceCollection services)
    {
        const string section = "Apis:School";

        services.AddHttpClient<IHealthApi, HealthApi>(section).Configure<HealthApi>(section);
        services.AddHttpClient<ISchoolApi, SchoolApi>().Configure<SchoolApi>(section);

        return services;
    }

    public static IServiceCollection AddTrustApi(this IServiceCollection services)
    {
        const string section = "Apis:Trust";

        services.AddHttpClient<IHealthApi, HealthApi>(section).Configure<HealthApi>(section);
        services.AddHttpClient<ITrustApi, TrustApi>().Configure<TrustApi>(section);

        return services;
    }

    public static IServiceCollection AddChartRenderingApi(this IServiceCollection services)
    {
        const string section = "Apis:ChartRendering";

        services.AddHttpClient<IHealthApi, HealthApi>(section).Configure<HealthApi>(section);
        services.AddHttpClient<IChartRenderingApi, ChartRenderingApi>().Configure<ChartRenderingApi>(section);

        return services;
    }

    public static IServiceCollection AddLegacyApis(this IServiceCollection services)
    {
        services.AddScoped<IItSpendApi, ItSpendApi>();
        services.AddScoped<IMetricRagRatingApi, MetricRagRatingApi>();
        services.AddScoped<ISchoolInsightApi, SchoolInsightApi>();
        services.AddScoped<ITrustInsightApi, TrustInsightApi>();
        services.AddScoped<ILocalAuthorityFinancesApi, LocalAuthorityFinancesApi>();
        services.AddScoped<IEducationHealthCarePlansApi, EducationHealthCarePlansApi>();
        services.AddScoped<IEstablishmentApi, EstablishmentApi>();
        services.AddScoped<IComparatorApi, ComparatorApi>();

        return services;
    }

    public static IServiceCollection AddContentApi(this IServiceCollection services)
    {
        const string section = "Apis:Content";

        services.AddHttpClient<IHealthApi, HealthApi>(section).Configure<HealthApi>(section);
        services.AddHttpClient<IBannerApi, BannerApi>().Configure<BannerApi>(section);
        services.AddHttpClient<ICommercialResourcesApi, CommercialResourcesApi>().Configure<CommercialResourcesApi>(section);
        services.AddHttpClient<IFilesApi, FilesApi>().Configure<FilesApi>(section);
        services.AddHttpClient<INewsApi, NewsApi>().Configure<BannerApi>(section);
        services.AddHttpClient<IYearsApi, YearsApi>().Configure<YearsApi>(section);

        return services;
    }

    public static IServiceCollection AddWebAssets(this IServiceCollection services)
    {
        services.AddOptions<WebAssetsOptions>()
            .BindConfiguration(WebAssetsConfigSectionPath)
            .ValidateDataAnnotations();

        return services;
    }

    public static IServiceCollection AddMarkdown(this IServiceCollection services, ConfigurationManager configuration)
    {
        return services.AddMarkdown(config => config.ConfigureMarkdigPipeline = b =>
        {
            // Bind the dependent config here as unable to consume in extension via DI (see request #3 in
            // https://github.com/xoofx/markdig/issues/362). This is a similar effort to the AddWebAssets()
            // extension method above, but is a one-off task when the first Markdown request is made.
            var options = new WebAssetsOptions();
            configuration.GetSection(WebAssetsConfigSectionPath).Bind(options);

            b.Extensions.AddIfNotAlready<GdsMarkdownExtension>();
            b.Extensions.AddIfNotAlready(new ImagePathMarkdownExtension(new OptionsWrapper<WebAssetsOptions>(options)));
            b.DisableHtml();
        });
    }

    private static IServiceCollection AddAntiForgery(this IServiceCollection services, bool isDevelopment)
    {
        return services
            .AddAntiforgery(options =>
            {
                options.Cookie.SecurePolicy = isDevelopment
                    ? CookieSecurePolicy.SameAsRequest
                    : CookieSecurePolicy.Always;
            });
    }

    private static AuthenticationBuilder AddDfeSignInCookie(this AuthenticationBuilder builder,
        DfeSignInOptions opts)
    {
        return builder
            .AddCookie(options =>
            {
                options.Cookie.Name = "dsi-education-benchmarking";
                options.ExpireTimeSpan = TimeSpan.FromHours(1);
                options.SlidingExpiration = true;
                options.Cookie.SameSite = SameSiteMode.Lax;

                options.Events = new CookieAuthenticationEvents
                {
                    OnRedirectToAccessDenied = context =>
                    {
                        context.Response.StatusCode = 403;
                        return Task.CompletedTask;
                    },
                    OnValidatePrincipal = async x =>
                    {
                        if (TimeIssuedIsValid(x.Properties.IssuedUtc))
                        {
                            var identity = x.Principal!.Identity as ClaimsIdentity ??
                                           throw new Exception("Missing identity claim");

                            var accessTokenClaim = identity.FindFirst(ClaimNames.AccessToken);
                            var refreshTokenClaim = identity.FindFirst(ClaimNames.RefreshToken);
                            var clientId = opts.Settings.ClientID;
                            var clientSecret = opts.Settings.ClientSecret;
                            var tokenEndpoint = opts.Settings.TokenEndPoint;

                            var client = new HttpClient();

                            var response = await client.RequestRefreshTokenAsync(new RefreshTokenRequest
                            {
                                Address = tokenEndpoint,
                                ClientId = clientId ?? throw new ArgumentNullException(nameof(clientId)),
                                ClientSecret = clientSecret,
                                RefreshToken = refreshTokenClaim != null ? refreshTokenClaim.Value : ""
                            });

                            if (!response.IsError)
                            {
                                identity.RemoveClaim(accessTokenClaim);
                                identity.RemoveClaim(refreshTokenClaim);
                                identity.AddClaims(new[]
                                {
                                    new Claim(ClaimNames.AccessToken, response.AccessToken ?? throw new ArgumentNullException(nameof(response.AccessToken))),
                                    new Claim(ClaimNames.RefreshToken, response.RefreshToken ?? throw new ArgumentNullException(nameof(response.RefreshToken)))
                                });

                                x.ShouldRenew = true;
                            }
                            else
                            {
                                opts.Events.OnRejectPrincipal(response);

                                x.RejectPrincipal();
                            }
                        }
                    }
                };
            });
    }

    private static bool TimeIssuedIsValid(DateTimeOffset? issuedUtc)
    {
        if (!issuedUtc.HasValue)
        {
            return false;
        }

        var timeElapsed = DateTimeOffset.UtcNow.Subtract(issuedUtc.Value);
        return timeElapsed > TimeSpan.FromMinutes(59.5);
    }

    private static AuthenticationBuilder AddDfeSignInOpenIdConnect(this AuthenticationBuilder builder,
        DfeSignInOptions opts)
    {
        return builder
            .AddOpenIdConnect(options =>
            {
                options.SignInScheme = CookieAuthenticationDefaults.AuthenticationScheme;
                options.MetadataAddress = opts.Settings.MetadataAddress;
                options.RequireHttpsMetadata = false;
                options.ClientId = opts.Settings.ClientID;
                options.NonceCookie.SameSite = SameSiteMode.None;
                options.CorrelationCookie.SameSite = SameSiteMode.None;
                options.ClientSecret = opts.Settings.ClientSecret;
                options.ResponseType = OpenIdConnectResponseType.Code;
                options.GetClaimsFromUserInfoEndpoint = true;
                options.SaveTokens = true;
                options.CallbackPath = new PathString(opts.Settings.CallbackPath);
                options.SignedOutCallbackPath = new PathString(opts.Settings.SignedOutCallbackPath);
                options.DisableTelemetry = true;
                options.Scope.Clear();
                options.Scope.Add("openid");
                options.Scope.Add("email");
                options.Scope.Add("profile");
                options.Scope.Add("organisation");
                options.Scope.Add("offline_access");

                //required to set user.identity.name
                options.TokenValidationParameters = new TokenValidationParameters
                {
                    NameClaimType = "name"
                };

                options.ProtocolValidator = new OpenIdConnectProtocolValidator
                {
                    RequireSub = true,
                    RequireStateValidation = false,
                    NonceLifetime = TimeSpan.FromMinutes(60)
                };

                options.Events = new OpenIdConnectEvents
                {
                    OnRedirectToIdentityProvider = context =>
                    {
                        var telemetry = context.HttpContext.RequestServices.GetRequiredService<ITelemetryClientWrapper>();
                        telemetry.TrackUserSignInInitiatedEvent(context);

                        return Task.CompletedTask;
                    },
                    OnMessageReceived = context =>
                    {
                        var isSpuriousAuthCbRequest =
                            context.Request.Path == options.CallbackPath &&
                            context.Request.Method == "GET" &&
                            !context.Request.Query.ContainsKey("code");

                        if (isSpuriousAuthCbRequest)
                        {
                            opts.Events.OnSpuriousAuthenticationRequest(context);

                            context.Response.Redirect("/");
                            context.HandleResponse();
                        }

                        return Task.CompletedTask;
                    },
                    OnRemoteFailure = ctx =>
                    {
                        opts.Events.OnRemoteFailure(ctx);

                        ctx.Response.Redirect("/");
                        ctx.HandleResponse();
                        return Task.CompletedTask;
                    },
                    OnTokenValidated = async context =>
                    {
                        var telemetry = context.HttpContext.RequestServices.GetRequiredService<ITelemetryClientWrapper>();

                        try
                        {
                            var organisation = context.Principal?.Organisation();
                            telemetry.TrackUserSignedInEvent(context, organisation);

                            var service = context.HttpContext.RequestServices.GetRequiredService<IClaimsIdentifierService>();
                            var (schools, trusts, localAuthorities) = await service.IdentifyValidClaims(organisation);

                            context.Principal?.ApplyClaims(context.TokenEndpointResponse?.AccessToken, schools, trusts, localAuthorities);
                            opts.Events.OnValidatedPrincipal(context);
                        }
                        catch (Exception ex)
                        {
                            opts.Events.OnNotValidatedPrincipal(context, ex);
                            context.Fail(ex);
                        }
                    }
                };
            });
    }

    public static IServiceCollection AddActionResults(this IServiceCollection services) => services
        .AddSingleton<IActionResultExecutor<CsvResult>, CsvResultActionResultExecutor>()
        .AddSingleton<IActionResultExecutor<CsvResults>, CsvResultsActionResultExecutor>()
        .AddSingleton<ICsvService, CsvService>();

    public static IServiceCollection AddValidation(this IServiceCollection services) => services
        .AddScoped<IFinancialPlanStageValidator, FinancialPlanStageValidator>()
        .AddScoped<IValidator<OrganisationIdentifier>, OrganisationIdentifierValidator>()
        .AddScoped<IValidator<LocalAuthorityComparatorSelectionViewModel>, LocalAuthorityComparatorSelectionViewModelValidator>();

    public static IServiceCollection AddUriBuilder(this IServiceCollection services)
    {
        services.AddOptions<UriOptions>()
            .BindConfiguration(UrisConfigSectionPath)
            .ValidateDataAnnotations();

        services.AddScoped<IUriBuilder, UriBuilder>();
        return services;
    }
}
