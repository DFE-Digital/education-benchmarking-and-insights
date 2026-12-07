namespace Web.App.ViewModels;

public record SchoolCensusChartTooltipViewModel
{
    public SchoolCensusChartTooltipData[]? Data { get; init; }
}

public record SchoolCensusChartTooltipData : SchoolChartTooltipData
{
    public string? ProgressBanding { get; init; }
    public string? SchoolType { get; init; }
    public string? ProgressBandingColour { get; init; }
    public bool ShouldShowKs4ProgressTag { get; init; }
    public bool TopRankedAttainment8 { get; init; }
    public bool ShouldShowAttainment8Tag { get; init; }
}
