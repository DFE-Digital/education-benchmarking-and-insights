using CommandLine;

namespace Core.Database;

[Verb("options")]
public class Options
{
    [Option('c', "connectionString", Required = true)]
    public string? ConnectionString { get; set; }

    [Option('t', "timeout", Required = false, Default = 600, HelpText = "Execution timeout in seconds for SQL commands.")]
    public int Timeout { get; set; } = 600;
}
