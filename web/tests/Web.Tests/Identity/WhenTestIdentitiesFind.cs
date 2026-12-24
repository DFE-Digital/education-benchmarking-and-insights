using Web.App.TestSignIn;
using Xunit;

namespace Web.Tests.Identity;

public class WhenTestIdentitiesFind
{
    [Theory]
    [InlineData("010: FBIT TEST - Multi-Academy Trust")]
    [InlineData("010: FBIT TEST - Multi-Academy Trust (Open)")]
    [InlineData("010: fbit test - multi-academy trust")]
    public void ShouldResolveKnownOrganisation(string label)
    {
        var identity = TestIdentities.Find(label);

        Assert.NotNull(identity);
        Assert.Equal("010", identity.CategoryId);
    }

    [Fact]
    public void ShouldReturnNullForUnknownOrganisation()
    {
        Assert.Null(TestIdentities.Find("999: Not a test organisation"));
    }

    [Fact]
    public void ShouldDeriveStableIds()
    {
        var first = TestIdentities.Find("01: FBIT TEST - Community School");
        var second = TestIdentities.Find("01: FBIT TEST - Community School");

        Assert.NotNull(first);
        Assert.NotNull(second);
        Assert.Equal(first.UserId, second.UserId);
        Assert.Equal(first.OrganisationId, second.OrganisationId);
    }
}
