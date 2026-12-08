using System.Net;
using AutoFixture;
using Web.App;
using Web.App.Domain;
using Xunit;

namespace Web.Integration.Tests.Pages.Schools.Census;

public class WhenRequestingCensusDownload : PageBase<SchoolBenchmarkingWebAppClient>
{
    private readonly App.Domain.Census[] _censuses;
    private readonly SchoolBenchmarkingWebAppClient _client;

    private const string BaseExpectedColumns =
        "SchoolName,SchoolType,LAName,URN,TotalPupils,Workforce,WorkforceHeadcount,Teachers,SeniorLeadership,TeachingAssistant,NonClassroomSupportStaff,AuxiliaryStaff,PercentTeacherWithQualifiedStatus";

    public WhenRequestingCensusDownload(SchoolBenchmarkingWebAppClient client) : base(client)
    {
        _client = client;
        _censuses = [.. Fixture.Build<App.Domain.Census>().CreateMany()];
    }

    [Theory]
    [InlineData(false, false)]
    [InlineData(true, false)]
    [InlineData(false, true)]
    public async Task CanReturnOkForDefaultComparatorSet(bool ks4ProgressBandingEnabled, bool attainment8Enabled)
    {
        var school = Fixture.Build<School>()
            .With(x => x.URN, "123456")
            .Create();

        var comparatorUrns = _censuses.Select(x => x.URN!).ToArray();

        var characteristics = _censuses
            .Select((c, i) => Fixture.Build<SchoolCharacteristic>()
                .With(x => x.URN, c.URN)
                .With(x => x.KS4ProgressBanding, "Well above average")
                .With(x => x.Attainment8, attainment8Enabled ? 50.0m + i : null)
                .Create())
            .ToArray();

        var comparatorSet = Fixture.Build<SchoolComparatorSet>()
            .With(x => x.Pupil, comparatorUrns)
            .Create();

        var disabledFeatures = new List<string>();
        if (!ks4ProgressBandingEnabled)
        {
            disabledFeatures.Add(FeatureFlags.KS4ProgressBanding);
        }
        if (!attainment8Enabled)
        {
            disabledFeatures.Add(FeatureFlags.Attainment8);
        }

        var response = await _client
            .SetupDisableFeatureFlags([.. disabledFeatures])
            .SetupEstablishment(school)
            .SetupSchool(school, characteristics: characteristics)
            .SetupComparatorSet(school, comparatorSet)
            .SetupCensus(censuses: _censuses)
            .SetupSchoolInsight(characteristics)
            .Get(Paths.SchoolCensusDownload(school.URN!));

        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        var expectedColumns = BuildExpectedColumns(ks4ProgressBandingEnabled, attainment8Enabled);

        await foreach (var tuple in response.GetFilesFromZip())
        {
            Assert.Equal("census-123456.csv", tuple.fileName);

            var csvLines = tuple.content.Split(Environment.NewLine);
            Assert.Equal(expectedColumns, csvLines.First());
            Assert.Equal(_censuses.Length, csvLines.Length - 1);
        }
    }

    [Theory]
    [InlineData(false, false)]
    [InlineData(true, false)]
    [InlineData(false, true)]
    public async Task CanReturnOkForUserDefinedComparatorSet(bool ks4ProgressBandingEnabled, bool attainment8Enabled)
    {
        var school = Fixture.Build<School>()
            .With(x => x.URN, "123456")
            .Create();

        var comparatorUrns = _censuses.Select(x => x.URN!).ToArray();

        var characteristics = _censuses
            .Select((c, i) => Fixture.Build<SchoolCharacteristic>()
                .With(x => x.URN, c.URN)
                .With(x => x.KS4ProgressBanding, "Well above average")
                .With(x => x.Attainment8, attainment8Enabled ? 50.0m + i : null)
                .Create())
            .ToArray();

        var comparatorSet = Fixture.Build<UserDefinedSchoolComparatorSet>()
            .With(x => x.Set, comparatorUrns)
            .Create();

        var userData = new[]
        {
            new UserData
            {
                Type = "comparator-set",
                Id = "Id"
            }
        };

        var disabledFeatures = new List<string>();
        if (!ks4ProgressBandingEnabled)
        {
            disabledFeatures.Add(FeatureFlags.KS4ProgressBanding);
        }
        if (!attainment8Enabled)
        {
            disabledFeatures.Add(FeatureFlags.Attainment8);
        }

        var response = await _client
            .SetupDisableFeatureFlags([.. disabledFeatures])
            .SetupEstablishment(school)
            .SetupSchool(school, characteristics: characteristics)
            .SetupComparatorSet(school, comparatorSet)
            .SetupCensus(censuses: _censuses)
            .SetupSchoolInsight(characteristics)
            .SetupUserData(userData)
            .Get(Paths.SchoolCensusDownload(school.URN!));

        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        var expectedColumns = BuildExpectedColumns(ks4ProgressBandingEnabled, attainment8Enabled);

        await foreach (var tuple in response.GetFilesFromZip())
        {
            Assert.Equal("census-123456.csv", tuple.fileName);

            var csvLines = tuple.content.Split(Environment.NewLine);
            Assert.Equal(expectedColumns, csvLines.First());
            Assert.Equal(_censuses.Length, csvLines.Length - 1);
        }
    }

    [Theory]
    [InlineData(false, false)]
    [InlineData(true, false)]
    [InlineData(false, true)]
    public async Task CanReturnOkForCustomDataComparatorSet(bool ks4ProgressBandingEnabled, bool attainment8Enabled)
    {
        const string customDataId = nameof(customDataId);
        const string schoolUrn = "123456";
        var school = Fixture.Build<School>()
            .With(x => x.URN, schoolUrn)
            .Create();

        var comparatorUrns = _censuses.Select(x => x.URN!).ToArray();

        var userDefinedComparatorSet = Fixture.Build<UserDefinedSchoolComparatorSet>()
            .With(x => x.Set, comparatorUrns)
            .Create();

        var comparatorSet = Fixture.Build<SchoolComparatorSet>()
            .With(x => x.Pupil, comparatorUrns)
            .Create();

        var customDataExpenditure = Fixture.Build<SchoolExpenditure>()
            .With(x => x.URN, schoolUrn)
            .Create();

        var characteristics = _censuses
            .Select((c, i) => Fixture.Build<SchoolCharacteristic>()
                .With(x => x.URN, c.URN)
                .With(x => x.KS4ProgressBanding, "Well above average")
                .With(x => x.Attainment8, attainment8Enabled ? 50.0m + i : null)
                .Create())
            .ToArray();

        var disabledFeatures = new List<string>();
        if (!ks4ProgressBandingEnabled)
        {
            disabledFeatures.Add(FeatureFlags.KS4ProgressBanding);
        }
        if (!attainment8Enabled)
        {
            disabledFeatures.Add(FeatureFlags.Attainment8);
        }

        var response = await _client
            .SetupDisableFeatureFlags([.. disabledFeatures])
            .SetupEstablishment(school)
            .SetupSchool(school, characteristics: characteristics)
            .SetupCustomComparatorSet(school, comparatorSet, userDefinedComparatorSet)
            .SetupCensus(censuses: _censuses)
            .SetupExpenditure(
                school,
                customDataIdentifier: customDataId,
                customDataExpenditure: customDataExpenditure)
            .SetupSchoolInsight(characteristics)
            .Get(Paths.SchoolCensusDownload(school.URN!, customDataId));

        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        var expectedColumns = BuildExpectedColumns(ks4ProgressBandingEnabled, attainment8Enabled);

        await foreach (var tuple in response.GetFilesFromZip())
        {
            Assert.Equal("census-123456.csv", tuple.fileName);

            var csvLines = tuple.content.Split(Environment.NewLine);
            Assert.Equal(expectedColumns, csvLines.First());
            Assert.Equal(_censuses.Length, csvLines.Length - 1);
        }
    }

    [Fact]
    public async Task CanReturnInternalServerError()
    {
        const string urn = "123456";
        var response = await _client
            .SetupComparatorSetApiWithException()
            .SetupCensusWithException()
            .Get(Paths.SchoolCensusDownload(urn));

        Assert.Equal(HttpStatusCode.InternalServerError, response.StatusCode);
    }

    private static string BuildExpectedColumns(bool ks4ProgressBandingEnabled, bool attainment8Enabled)
    {
        var columns = BaseExpectedColumns;

        if (attainment8Enabled)
        {
            columns += ",TopRankedAttainment8";
        }

        if (ks4ProgressBandingEnabled)
        {
            columns += ",ProgressBanding";
        }

        return columns;
    }
}
