using Web.App.Domain;
using Web.App.Domain.Charts;
using Web.App.Domain.Schools;
using Web.App.Infrastructure.Apis;
using Web.App.Infrastructure.Apis.Insight;
using Web.App.Infrastructure.Extensions;

namespace Web.App.Services;

public record SchoolCensusCategoryData(
    SchoolCensusCategories.Category Category,
    CensusDimensions.ResultAsOptions ResultAs,
    Census[] Data);

public interface ISchoolCensusService
{
    Task<Dictionary<SchoolCensusCategories.Category, SchoolCensusCategoryData>> GetCensusDataAsync(
        string[]? comparatorUrns,
        IReadOnlyDictionary<SchoolCensusCategories.Category, CensusDimensions.ResultAsOptions>? resultsAs = null);
}

public class SchoolCensusService(ICensusApi censusApi) : ISchoolCensusService
{
    public async Task<Dictionary<SchoolCensusCategories.Category, SchoolCensusCategoryData>> GetCensusDataAsync(
        string[]? comparatorUrns,
        IReadOnlyDictionary<SchoolCensusCategories.Category, CensusDimensions.ResultAsOptions>? resultsAs = null)
    {
        if (comparatorUrns is null or { Length: 0 })
        {
            return SchoolCensusCategories.All.ToDictionary(
                c => c,
                c => new SchoolCensusCategoryData(c, c.ResolveResultAs(resultsAs), []));
        }

        var tasks = SchoolCensusCategories.All.Select(async category =>
        {
            var effectiveResultAs = category.ResolveResultAs(resultsAs);
            var query = BuildQuery(category.GetApiCategory(), effectiveResultAs.GetQueryParam(), comparatorUrns);
            var data = await censusApi.Query(query).GetResultOrDefault<Census[]>() ?? [];

            return new SchoolCensusCategoryData(category, effectiveResultAs, data);
        });

        var results = await Task.WhenAll(tasks);
        return results.ToDictionary(r => r.Category);
    }

    private static ApiQuery BuildQuery(
        string category,
        string dimension,
        IEnumerable<string>? urns = null)
    {
        var query = new ApiQuery()
            .AddIfNotNull("category", category)
            .AddIfNotNull("dimension", dimension);

        foreach (var urn in urns ?? [])
        {
            query.AddIfNotNull("urns", urn);
        }

        return query;
    }
}
