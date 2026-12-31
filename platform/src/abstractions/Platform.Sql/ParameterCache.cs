using System.Collections.Concurrent;
using System.Runtime.CompilerServices;
using Platform.Sql.QueryBuilders;

namespace Platform.Sql;

public static class ParameterCache
{
    private static readonly TimeSpan CacheDuration = TimeSpan.FromMinutes(5);
    private static readonly ConditionalWeakTable<IDatabaseFactory, CachedEntry> Cache = new();

    public static async Task<(int StartYear, int EndYear)?> GetYearsOverallPhaseRangeAsync(
        this IDatabaseFactory dbFactory,
        string overallPhase,
        string financeType,
        CancellationToken cancellationToken = default)
    {
        var entry = Cache.GetOrCreateValue(dbFactory);
        var snapshot = await entry.GetOrLoadAsync(dbFactory, cancellationToken);
        return snapshot.TryGetValue((overallPhase, financeType), out var range) ? range : null;
    }

    private sealed class CachedEntry
    {
        private readonly SemaphoreSlim _semaphore = new(1, 1);
        private DateTime _expiresAtUtc = DateTime.MinValue;
        private Dictionary<(string OverallPhase, string FinanceType), (int StartYear, int EndYear)>? _ranges;

        public async Task<Dictionary<(string OverallPhase, string FinanceType), (int StartYear, int EndYear)>> GetOrLoadAsync(
            IDatabaseFactory dbFactory,
            CancellationToken cancellationToken)
        {
            if (_ranges is not null && DateTime.UtcNow < _expiresAtUtc)
            {
                return _ranges;
            }

            await _semaphore.WaitAsync(cancellationToken);
            try
            {
                if (_ranges is not null && DateTime.UtcNow < _expiresAtUtc)
                {
                    return _ranges;
                }

                using var conn = await dbFactory.GetConnection();
                var rows = await conn.QueryAsync<YearsOverallPhaseRow>(new YearsOverallPhaseQuery(), cancellationToken);

                var map = new Dictionary<(string, string), (int, int)>();
                foreach (var row in rows)
                {
                    if (!string.IsNullOrEmpty(row.OverallPhase) && !string.IsNullOrEmpty(row.FinanceType))
                    {
                        map[(row.OverallPhase, row.FinanceType)] = (row.StartYear, row.EndYear);
                    }
                }

                _ranges = map;
                _expiresAtUtc = DateTime.UtcNow.Add(CacheDuration);
                return _ranges;
            }
            finally
            {
                _semaphore.Release();
            }
        }
    }

    // ReSharper disable once ClassNeverInstantiated.Local
    private sealed record YearsOverallPhaseRow
    {
        public string OverallPhase { get; init; } = string.Empty;
        public string FinanceType { get; init; } = string.Empty;
        public int StartYear { get; init; }
        public int EndYear { get; init; }
    }
}
