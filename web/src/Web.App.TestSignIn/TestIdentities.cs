namespace Web.App.TestSignIn;

/// <summary>
///     The DSI pre-production test organisations (see docs: "DSI Test Organisations").
/// </summary>
public static class TestIdentities
{
    private const string OpenSuffix = " (Open)";

    private static readonly TestIdentity[] All =
    [
        new("002: FBIT TEST - Local Authority", "FBIT TEST - Local Authority", TestIdentity.LocalAuthorityCategory, "Local Authority", EstablishmentNumber: 6),
        new("010: FBIT TEST - Multi-Academy Trust", "FBIT TEST - Multi-Academy Trust", TestIdentity.MultiAcademyTrustCategory, "Multi-Academy Trust", CompanyRegistrationNumber: 1),
        Sat(1, 2), Sat(2, 3), Sat(3, 4), Sat(4, 5), Sat(5, 6), Sat(6, 7),
        School("01", "Community School", 777042),
        School("05", "Foundation School", 777043),
        School("07", "Community Special School", 777044),
        School("14", "Pupil Referral Unit", 777045),
        School("15", "LA Nursery School", 777046),
        School("32", "Special Post 16 Institution", 777047)
    ];

    public static IReadOnlyCollection<TestIdentity> Available => All;

    /// <summary>
    ///     Finds an identity from the organisation label used by tests, e.g. "01: FBIT TEST - Community School (Open)".
    /// </summary>
    public static TestIdentity? Find(string? label)
    {
        if (string.IsNullOrWhiteSpace(label))
        {
            return null;
        }

        var key = label.Trim();
        if (key.EndsWith(OpenSuffix, StringComparison.OrdinalIgnoreCase))
        {
            key = key[..^OpenSuffix.Length];
        }

        return All.FirstOrDefault(i => string.Equals(i.Key, key, StringComparison.OrdinalIgnoreCase));
    }

    private static TestIdentity Sat(int number, int companyNumber) => new(
        $"013: FBIT TEST - Single-Academy Trust {number}",
        $"FBIT TEST - Single-Academy Trust {number}",
        TestIdentity.SingleAcademyTrustCategory,
        "Single-Academy Trust",
        CompanyRegistrationNumber: companyNumber);

    private static TestIdentity School(string typeCode, string name, int urn) => new(
        $"{typeCode}: FBIT TEST - {name}",
        $"FBIT TEST - {name}",
        TestIdentity.EstablishmentCategory,
        "Establishment",
        urn);
}
