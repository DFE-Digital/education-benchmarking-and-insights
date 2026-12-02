using Web.App.Domain.Schools;
using Web.App.Infrastructure.Apis;

namespace Web.App.Domain.Charts;

public record SchoolCensusHorizontalBarChartRequest : PostHorizontalBarChartRequest<SchoolCensusDatum>
{
    public SchoolCensusHorizontalBarChartRequest(
        string uuid,
        string urn,
        SchoolCensusCategories.Category category,
        SchoolCensusDatum[] data,
        Func<string, string?> linkFormatter,
        CensusDimensions.ResultAsOptions resultsAs)
    {
        BarHeight = 22;
        Data = data;
        HighlightKey = urn;
        Id = uuid;
        KeyField = nameof(SchoolCensusDatum.Urn).ToLowerInvariant();
        LabelField = "schoolName";
        LabelFormat = "%2$s";
        LinkFormat = linkFormatter("%1$s");
        MissingDataLabel = "No data submitted";
        Sort = "desc";
        Width = 700;
        ValueField = nameof(SchoolCensusDatum.Value).ToLowerInvariant();
        ValueType = category.GetValueType(resultsAs);
        XAxisLabel = category.GetXAxisLabel(resultsAs);
    }
}
