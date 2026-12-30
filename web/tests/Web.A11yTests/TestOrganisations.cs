namespace Web.A11yTests;

public static class TestOrganisations
{
    public const string LocalAuthorityCode = "006";
    public const string LocalAuthoritySchool = "990033";

    public const string DefaultSchool = "777042";
    public const string DefaultTrust = "00000001";

    private const string LocalAuthority = "002: FBIT TEST - Local Authority";
    private const string MultiAcademyTrust = "010: FBIT TEST - Multi-Academy Trust";

    private static readonly Dictionary<string, string> Schools = new()
    {
        ["777042"] = "01: FBIT TEST - Community School",
        ["777043"] = "05: FBIT TEST - Foundation School",
        ["777044"] = "07: FBIT TEST - Community Special School",
        ["777045"] = "14: FBIT TEST - Pupil Referral Unit",
        ["777046"] = "15: FBIT TEST - LA Nursery School",
        ["777047"] = "32: FBIT TEST - Special Post 16 Institution"
    };

    private static readonly Dictionary<int, string> Trusts = new()
    {
        [1] = MultiAcademyTrust,
        [2] = "013: FBIT TEST - Single-Academy Trust 1",
        [3] = "013: FBIT TEST - Single-Academy Trust 2",
        [4] = "013: FBIT TEST - Single-Academy Trust 3",
        [5] = "013: FBIT TEST - Single-Academy Trust 4",
        [6] = "013: FBIT TEST - Single-Academy Trust 5",
        [7] = "013: FBIT TEST - Single-Academy Trust 6"
    };

    public static bool IsSchool(string urn) => Schools.ContainsKey(urn);

    public static bool IsTrust(string companyNumber) => int.TryParse(companyNumber, out var number) && Trusts.ContainsKey(number);

    public static string ForPageUrl(string pageUrl)
    {
        if (pageUrl.StartsWith("/local-authority/", StringComparison.OrdinalIgnoreCase))
        {
            return LocalAuthority;
        }

        if (pageUrl.StartsWith("/trust/", StringComparison.OrdinalIgnoreCase))
        {
            return int.TryParse(TestConfiguration.Trust, out var companyNumber) && Trusts.TryGetValue(companyNumber, out var trust)
                ? trust
                : throw new InvalidOperationException($"No test sign-in organisation for trust '{TestConfiguration.Trust}'");
        }

        return Schools.TryGetValue(TestConfiguration.School, out var school)
            ? school
            : throw new InvalidOperationException($"No test sign-in organisation for school '{TestConfiguration.School}'");
    }
}
