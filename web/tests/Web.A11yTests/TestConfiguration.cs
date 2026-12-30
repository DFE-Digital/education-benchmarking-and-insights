using Microsoft.Extensions.Configuration;

namespace Web.A11yTests;

public static class TestConfiguration
{
    public static IConfiguration Instance => new ConfigurationBuilder()
#if !DEBUG
        .AddJsonFile("appsettings.json", optional: false)
#else
        .AddJsonFile("appsettings.local.json", false)
#endif
        .Build();

    public static ApiEndpoint Benchmark => Instance.GetSection(nameof(Benchmark)).Get<ApiEndpoint>() ??
                                           throw new InvalidOperationException(
                                               "Benchmark API missing from configuration");

    public static string School => Instance.GetValue<string>("SchoolUrn") is { } urn && TestOrganisations.IsSchool(urn)
        ? urn
        : TestOrganisations.DefaultSchool;

    public static string Trust => Instance.GetValue<string>("TrustCompanyNo") is { } companyNumber && TestOrganisations.IsTrust(companyNumber)
        ? companyNumber
        : TestOrganisations.DefaultTrust;

    public static string LocalAuthority => Instance.GetValue<string>("LaCode") ??
                                           throw new InvalidOperationException("Local Authority Code missing from configuration");

    public static string NewsSlug => Instance.GetValue<string>("NewsSlug") ??
                                     throw new InvalidOperationException("News slug missing from configuration");

    public static bool Headless => Instance.GetValue<bool?>("Headless") ?? true;

    public record ApiEndpoint
    {
        public string? Host { get; init; }
        public string? Key { get; init; }
    }
}
