using System.Security.Cryptography;
using System.Text;

namespace Web.App.TestSignIn;

/// <summary>
///     A DfE Sign-in test organisation that a user can be signed in as. Mirrors the shape of the DSI
///     organisation returned by the real sign-in flow, without depending on Web.App types.
/// </summary>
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
