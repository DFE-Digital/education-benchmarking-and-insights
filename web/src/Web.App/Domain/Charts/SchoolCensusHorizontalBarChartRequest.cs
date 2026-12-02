using Web.App.Domain.Schools;
using Web.App.Infrastructure.Apis;

namespace Web.App.Domain.Charts;

public record SchoolCensusHorizontalBarChartRequest : PostHorizontalBarChartRequest<SchoolCensusDatum>
{
    public SchoolCensusHorizontalBarChartRequest(
        string uuid,
        string urn,
        SchoolCensusCategories.Category category,
        SchoolCensusDatum[] filteredData,
        Func<string, string?> linkFormatter,
        CensusDimensions.ResultAsOptions resultsAs,
        CensusDimensions.BandingsAsOptions[] bandingsAs,
        bool displayAttainment8)
    {
        BarHeight = 22;
        Data = filteredData;
        HighlightKey = urn;
        Id = uuid;
        KeyField = nameof(SchoolCensusDatum.Urn).ToLowerInvariant();
        LabelField = "schoolName";
        LabelFormat = "%2$s";
        LinkFormat = linkFormatter("%1$s");
        MissingDataLabel = "No data submitted";
        Sort = "desc";
        Width = 610;
        ValueField = nameof(SchoolCensusDatum.Value).ToLowerInvariant();
        ValueType = category.GetValueType(resultsAs);
        XAxisLabel = category.GetXAxisLabel(resultsAs);

        if (bandingsAs is not { Length: > 0 } && !displayAttainment8)
        {
            return;
        }

        GroupedKeys = new ChartRequestGroupedKeys();

        var legendLabels = new List<string>
        {
            ChartLegendLabels.ChosenSchool
        };

        if (bandingsAs.Contains(CensusDimensions.BandingsAsOptions.WellAbove))
        {
            AddBandingGroup(
                filteredData,
                KS4ProgressBandings.Banding.WellAboveAverage,
                GroupType.Progress8WellAboveAverage);
            legendLabels.Add(KS4ProgressBandings.Banding.WellAboveAverage.ToStringValue());
        }

        if (bandingsAs.Contains(CensusDimensions.BandingsAsOptions.Above))
        {
            AddBandingGroup(
                filteredData,
                KS4ProgressBandings.Banding.AboveAverage,
                GroupType.Progress8AboveAverage);
            legendLabels.Add(KS4ProgressBandings.Banding.AboveAverage.ToStringValue());
        }

        if (displayAttainment8)
        {
            var items = filteredData
                .Where(x => x.TopRankedAttainment8)
                .Select(x => x.Urn!)
                .ToArray();

            if (items.Length > 0)
            {
                GroupedKeys[GroupType.TopRankedAttainment8] = items;
                legendLabels.Add(ChartLegendLabels.TopRankedAttainment8);
            }
        }

        LegendLabels = legendLabels.Count > 1 ? [.. legendLabels] : null;
    }

    private void AddBandingGroup(
        SchoolCensusDatum[] data,
        KS4ProgressBandings.Banding banding,
        string groupType)
    {
        var items = data
            .Where(x => x.ProgressBanding == banding.ToStringValue())
            .Select(x => x.Urn!)
            .ToArray();

        if (items.Length > 0)
        {
            GroupedKeys?[groupType] = items;
        }
    }
}
