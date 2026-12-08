using Web.App.Domain;
using Web.App.Domain.Charts;
using Web.App.Domain.Schools;
using Web.App.Extensions;
using Web.App.ViewModels.Shared;

namespace Web.App.ViewModels;

public class SchoolCensusViewModel(
    School school,
    string? userDefinedSetId = null,
    string? customDataId = null,
    Census? census = null,
    SchoolComparatorSet? defaultComparatorSet = null,
    KS4ProgressBandings? ks4ProgressBandings = null,
    List<SchoolCensusCategoryViewModel>? categories = null,
    IReadOnlyList<string>? topRankedAttainment8 = null)
{
    public string? Urn => school.URN;
    public string? Name => school.SchoolName;
    public bool IsPartOfTrust => school.IsPartOfTrust;
    public string? UserDefinedSetId => userDefinedSetId;
    public string? CustomDataId => customDataId;
    public decimal? TotalPupils => census?.TotalPupils;

    public bool HasDefaultComparatorSet => defaultComparatorSet != null
                                           && defaultComparatorSet.Pupil.Any(p => !string.IsNullOrWhiteSpace(p));

    public KS4ProgressBanding[] WellOrAboveAverageKS4ProgressBandingsInComparatorSet => ks4ProgressBandings?.Items
        .Where(i => i.Banding is KS4ProgressBandings.Banding.WellAboveAverage or KS4ProgressBandings.Banding.AboveAverage)
        .ToArray() ?? [];
    public bool HasProgressIndicators => WellOrAboveAverageKS4ProgressBandingsInComparatorSet.Length > 0;
    public bool HasTopRankedAttainment8 => topRankedAttainment8?.Count > 0;

    public CensusDimensions.BandingsAsOptions[] AvailableBandingsAs =>
    [
        .. WellOrAboveAverageKS4ProgressBandingsInComparatorSet
            .Select(x => KS4ProgressBandings.ToSchoolCensusBandingsAsOption(x.Banding))
            .Where(x => x.HasValue)
            .Select(x => x!.Value)
            .Distinct()
            .OrderBy(x => x)
    ];

    public bool HasUserDefinedSet => !string.IsNullOrEmpty(UserDefinedSetId);
    public bool HasCustomData => !string.IsNullOrEmpty(CustomDataId);
    public bool HasMissingComparatorSet => !HasUserDefinedSet && !HasDefaultComparatorSet;

    public List<SchoolCensusCategoryViewModel> Categories => categories ?? [];
    public Views.ViewAsOptions ViewAs { get; init; } = Views.ViewAsOptions.Chart;
    public Dictionary<SchoolCensusCategories.Category, CensusDimensions.ResultAsOptions> ResultsAs { get; init; } = [];
    public CensusDimensions.BandingsAsOptions[] BandingsAs { get; init; } = [];
    public bool DisplayAttainment8 { get; init; }
    public string? SeniorLeadershipUrl { get; init; }

    public SchoolCensusChartTooltipData[] TooltipData =>
    [
        .. Categories
            .SelectMany(c => c.Data)
            .Where(d => !string.IsNullOrWhiteSpace(d.Urn))
            .GroupBy(d => d.Urn!)
            .Select(g =>
            {
                var d = g.First();
                var banding = d.ProgressBanding.ToBanding() ?? KS4ProgressBandings.Banding.Unknown;

                return new SchoolCensusChartTooltipData
                {
                    Urn = d.Urn,
                    SchoolName = d.SchoolName,
                    SchoolType = d.SchoolType,
                    LAName = d.LAName,
                    TotalPupils = d.TotalPupils,
                    ProgressBanding = d.ProgressBanding,
                    ProgressBandingColour = banding.ToGdsColour(),
                    ShouldShowKs4ProgressTag = KS4ProgressBandings.ShouldShowTagForSchoolCensus(banding, BandingsAs),
                    TopRankedAttainment8 = d.TopRankedAttainment8,
                    ShouldShowAttainment8Tag = DisplayAttainment8 && d.TopRankedAttainment8
                };
            })
    ];

    public FinanceToolsViewModel Tools => new(
        school.URN,
        FinanceTools.FinancialPlanning,
        FinanceTools.CompareYourCosts);

    public FinanceToolsViewModel CustomTools => new(
        school.URN,
        FinanceTools.SpendingComparison,
        FinanceTools.CompareYourCosts,
        FinanceTools.Spending);

    public static class FormFieldNames
    {
        private const string ResultsAs = "resultsAs";
        public const string Fragment = "fragment";
        public static string ResultAsFor(SchoolCensusCategories.Category category) =>
            $"{ResultsAs}[{category}]";
    }
}

public class SchoolCensusCategoryViewModel
{
    public required SchoolCensusCategories.Category Category { get; init; }
    public required CensusDimensions.ResultAsOptions ResultAs { get; init; }
    public required SchoolCensusDatum[] Data { get; init; }
    public string? ChartSvg { get; set; }
    public string Uuid { get; } = Guid.NewGuid().ToString();

    public string Heading => Category.GetHeading();
    public string Slug => Category.ToString().ToSlug();
    public string SectionId => $"school-census-{Slug}";
    public string ResultAsFieldName => SchoolCensusViewModel.FormFieldNames.ResultAsFor(Category);
    public CensusDimensions.ResultAsOptions[] AllowedResultsAs => Category.GetAllowedResultsAs();
    public bool HasNonDefaultResultAs =>
        AllowedResultsAs.Length > 0 && ResultAs != Category.GetDefaultResultAs();
}

public class SchoolCensusDataViewModel(
    SchoolCensusCategoryViewModel category,
    string urn,
    CensusDimensions.BandingsAsOptions[]? bandingsAs = null,
    bool displayAttainment8 = false)
{
    public SchoolCensusCategoryViewModel Category => category;
    public string Urn => urn;
    public CensusDimensions.BandingsAsOptions[]? BandingsAs => bandingsAs;
    public bool DisplayAttainment8 => displayAttainment8;
}

public class CensusProgressBandingCellViewModel(
    CensusDimensions.BandingsAsOptions[] selectedBandings,
    string? progressBanding)
{
    public KS4ProgressBandings.Banding ProgressBanding { get; init; } =
        progressBanding.ToBanding() ?? KS4ProgressBandings.Banding.Unknown;

    public CensusDimensions.BandingsAsOptions[] SelectedBandings => selectedBandings;

    public bool ShouldShowTag =>
        KS4ProgressBandings.ShouldShowTagForSchoolCensus(ProgressBanding, SelectedBandings);
}

public class SchoolCensusCategorySectionViewModel
{
    public required SchoolCensusCategoryViewModel Category { get; init; }
    public string? Urn { get; init; }
    public Views.ViewAsOptions ViewAs { get; init; } = Views.ViewAsOptions.Chart;
    public CensusDimensions.BandingsAsOptions[] BandingsAs { get; init; } = [];
    public bool DisplayAttainment8 { get; init; }
    public string? SeniorLeadershipUrl { get; init; }
    public IEnumerable<SchoolCensusCategoryViewModel> OtherCategories { get; init; } = [];
}
