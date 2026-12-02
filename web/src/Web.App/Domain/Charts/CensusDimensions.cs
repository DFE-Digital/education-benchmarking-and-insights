using Web.App.Extensions;
// ReSharper disable ConvertToExtensionBlock

namespace Web.App.Domain.Charts;

public static class CensusDimensions
{
    public enum ResultAsOptions
    {
        Total = 0,
        PercentWorkforce = 1,
        HeadcountPerFte = 2,
        PupilsPerStaffRole = 3
    }

    public static readonly ResultAsOptions[] All =
    [
        ResultAsOptions.Total,
        ResultAsOptions.HeadcountPerFte,
        ResultAsOptions.PercentWorkforce,
        ResultAsOptions.PupilsPerStaffRole
    ];

    public static readonly ResultAsOptions[] SeniorLeadershipOptions =
    [
        ResultAsOptions.Total,
        ResultAsOptions.PercentWorkforce
    ];

    public enum BandingsAsOptions
    {
        WellAbove = 0,
        Above = 1
    }

    public static readonly BandingsAsOptions[] AllBandingsAs =
    [
        BandingsAsOptions.WellAbove,
        BandingsAsOptions.Above
    ];

    public static string GetBandingAsDescription(this BandingsAsOptions option) => option switch
    {
        BandingsAsOptions.WellAbove => "Well above average",
        BandingsAsOptions.Above => "Above average",
        _ => throw new ArgumentOutOfRangeException(nameof(option))
    };

    public static string GetQueryParam(this ResultAsOptions option) => option switch
    {
        ResultAsOptions.Total => "Total",
        ResultAsOptions.PercentWorkforce => "PercentWorkforce",
        ResultAsOptions.HeadcountPerFte => "HeadcountPerFte",
        ResultAsOptions.PupilsPerStaffRole => "PupilsPerStaffRole",
        _ => throw new ArgumentOutOfRangeException(nameof(option))
    };

    public static string GetValueType(this ResultAsOptions option) => option switch
    {
        ResultAsOptions.Total or ResultAsOptions.HeadcountPerFte or ResultAsOptions.PupilsPerStaffRole => ValueType.Numeric,
        ResultAsOptions.PercentWorkforce => ValueType.Percent,
        _ => throw new ArgumentOutOfRangeException(nameof(option))
    };

    public static string GetXAxisLabel(this ResultAsOptions option) => option switch
    {
        ResultAsOptions.Total => "total",
        ResultAsOptions.PercentWorkforce => "percentage of workforce",
        ResultAsOptions.HeadcountPerFte => "headcount per FTE",
        ResultAsOptions.PupilsPerStaffRole => "pupils per staff role",
        _ => throw new ArgumentOutOfRangeException(nameof(option))
    };

    public static string GetFormattedValue(this ResultAsOptions option, decimal? value) => option switch
    {
        ResultAsOptions.Total or ResultAsOptions.HeadcountPerFte or ResultAsOptions.PupilsPerStaffRole => value.ToSimpleDisplay(),
        ResultAsOptions.PercentWorkforce => value.ToPercent(),
        _ => throw new ArgumentOutOfRangeException(nameof(option))
    };

    public static string GetDescription(this ResultAsOptions option) => option switch
    {
        ResultAsOptions.Total => "total",
        ResultAsOptions.PercentWorkforce => "percentage of workforce",
        ResultAsOptions.HeadcountPerFte => "headcount per FTE",
        ResultAsOptions.PupilsPerStaffRole => "pupils per staff role",
        _ => throw new ArgumentOutOfRangeException(nameof(option))
    };

    public static string GetTableHeader(this ResultAsOptions option) => option switch
    {
        ResultAsOptions.Total => "Total",
        ResultAsOptions.PercentWorkforce => "Percentage of workforce",
        ResultAsOptions.HeadcountPerFte => "Headcount per FTE",
        ResultAsOptions.PupilsPerStaffRole => "Pupils per staff role",
        _ => throw new ArgumentOutOfRangeException(nameof(option))
    };
}
