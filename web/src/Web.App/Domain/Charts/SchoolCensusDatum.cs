namespace Web.App.Domain.Charts;

public record SchoolCensusDatum
{
    public string? Urn { get; init; }
    public string? SchoolName { get; init; }
    public string? LAName { get; init; }
    public string? SchoolType { get; init; }
    public decimal? TotalPupils { get; init; }
    public decimal? Value { get; init; }
    public string? ProgressBanding { get; init; }
    public bool TopRankedAttainment8 { get; init; }
}
