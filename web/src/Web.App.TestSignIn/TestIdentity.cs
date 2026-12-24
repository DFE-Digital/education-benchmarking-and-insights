using System.Security.Cryptography;
using System.Text;

namespace Web.App.TestSignIn;

/// <summary>
///     A DfE Sign-in test organisation that a user can be signed in as. Mirrors the shape of the DSI
///     organisation returned by the real sign-in flow, without depending on Web.App types.
/// </summary>
/// <param name="Key">Identifier used by tests, e.g. "010: FBIT TEST - Multi-Academy Trust".</param>
/// <param name="Name">Organisation name.</param>
/// <param name="CategoryId">DSI organisation category (013 = SAT, 010 = MAT, 002 = LA, 001 = establishment).</param>
/// <param name="CategoryName">DSI organisation category name.</param>
/// <param name="Urn">School URN, where the organisation is a school.</param>
/// <param name="EstablishmentNumber">Local authority establishment number, where the organisation is a local authority.</param>
/// <param name="CompanyRegistrationNumber">Trust company registration number, where the organisation is a trust.</param>
public sealed record TestIdentity(
    string Key,
    string Name,
    string CategoryId,
    string CategoryName,
    int? Urn = null,
    int? EstablishmentNumber = null,
    int? CompanyRegistrationNumber = null)
{
    public const string MultiAcademyTrustCategory = "010";
    public const string SingleAcademyTrustCategory = "013";
    public const string LocalAuthorityCategory = "002";
    public const string EstablishmentCategory = "001";

    public string Email => $"e2e.{Key.Split(':')[0].Trim()}@fbit.test".ToLowerInvariant();

    public Guid UserId => DeterministicGuid($"user:{Key}");

    public Guid OrganisationId => DeterministicGuid($"organisation:{Key}");

    private static Guid DeterministicGuid(string value) =>
        new(SHA256.HashData(Encoding.UTF8.GetBytes(value))[..16]);
}
