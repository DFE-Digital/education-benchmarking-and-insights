using Web.App.Domain.Charts;
using Web.App.Extensions;
// ReSharper disable ConvertToExtensionBlock

namespace Web.App.Domain.Schools;

public static class SchoolCensusCategories
{
    public enum Category
    {
        WorkforceFte = 0,
        TeachersFte = 1,
        TeachersQualified = 2,
        SeniorLeadershipFte = 3,
        TeachingAssistantsFte = 4,
        NonClassroomSupportStaffFte = 5,
        AuxiliaryStaffFte = 6,
        WorkforceHeadcount = 7
    }

    public static readonly Category[] All =
    [
        Category.WorkforceFte,
        Category.TeachersFte,
        Category.TeachersQualified,
        Category.SeniorLeadershipFte,
        Category.TeachingAssistantsFte,
        Category.NonClassroomSupportStaffFte,
        Category.AuxiliaryStaffFte,
        Category.WorkforceHeadcount
    ];

    public static string GetApiCategory(this Category category) => category switch
    {
        Category.WorkforceFte => "WorkforceFte",
        Category.TeachersFte => "TeachersFte",
        Category.TeachersQualified => "TeachersQualified",
        Category.SeniorLeadershipFte => "SeniorLeadershipFte",
        Category.TeachingAssistantsFte => "TeachingAssistantsFte",
        Category.NonClassroomSupportStaffFte => "NonClassroomSupportStaffFte",
        Category.AuxiliaryStaffFte => "AuxiliaryStaffFte",
        Category.WorkforceHeadcount => "WorkforceHeadcount",
        _ => throw new ArgumentOutOfRangeException(nameof(category))
    };

    public static string GetHeading(this Category category) => category switch
    {
        Category.WorkforceFte => "School workforce (Full Time Equivalent)",
        Category.TeachersFte => "Total number of teachers (Full Time Equivalent)",
        Category.TeachersQualified => "Teachers with qualified teacher status (percentage)",
        Category.SeniorLeadershipFte => "Senior Leadership (Full Time Equivalent)",
        Category.TeachingAssistantsFte => "Teaching Assistants (Full Time Equivalent)",
        Category.NonClassroomSupportStaffFte => "Non-classroom support staff - excluding auxiliary staff (Full Time Equivalent)",
        Category.AuxiliaryStaffFte => "Auxiliary staff (Full Time Equivalent)",
        Category.WorkforceHeadcount => "School workforce (Headcount)",
        _ => throw new ArgumentOutOfRangeException(nameof(category))
    };

    public static decimal? GetValue(this Category category, Census c) => category switch
    {
        Category.WorkforceFte => c.Workforce,
        Category.TeachersFte => c.Teachers,
        Category.TeachersQualified => c.PercentTeacherWithQualifiedStatus,
        Category.SeniorLeadershipFte => c.SeniorLeadership,
        Category.TeachingAssistantsFte => c.TeachingAssistant,
        Category.NonClassroomSupportStaffFte => c.NonClassroomSupportStaff,
        Category.AuxiliaryStaffFte => c.AuxiliaryStaff,
        Category.WorkforceHeadcount => c.WorkforceHeadcount,
        _ => null
    };

    public static CensusDimensions.ResultAsOptions GetDefaultResultAs(this Category category) => category switch
    {
        Category.TeachersQualified => CensusDimensions.ResultAsOptions.Total,
        _ => CensusDimensions.ResultAsOptions.PupilsPerStaffRole
    };

    public static CensusDimensions.ResultAsOptions[] GetAllowedResultsAs(this Category category) => category switch
    {
        Category.TeachersQualified => [],
        Category.WorkforceFte =>
        [
            CensusDimensions.ResultAsOptions.Total,
            CensusDimensions.ResultAsOptions.HeadcountPerFte,
            CensusDimensions.ResultAsOptions.PupilsPerStaffRole
        ],
        Category.WorkforceHeadcount =>
        [
            CensusDimensions.ResultAsOptions.Total,
            CensusDimensions.ResultAsOptions.PupilsPerStaffRole
        ],
        _ => CensusDimensions.All
    };

    public static CensusDimensions.ResultAsOptions ResolveResultAs(
        this Category category,
        IReadOnlyDictionary<Category, CensusDimensions.ResultAsOptions>? selections)
    {
        var allowed = category.GetAllowedResultsAs();
        if (allowed.Length == 0)
        {
            return category.GetDefaultResultAs();
        }

        if (selections != null
            && selections.TryGetValue(category, out var selected)
            && allowed.Contains(selected))
        {
            return selected;
        }

        return category.GetDefaultResultAs();
    }

    public static string GetValueType(this Category category, CensusDimensions.ResultAsOptions resultAs) =>
        category == Category.TeachersQualified
            ? Charts.ValueType.Percent
            : resultAs.GetValueType();

    public static string GetXAxisLabel(this Category category, CensusDimensions.ResultAsOptions resultAs) =>
        category == Category.TeachersQualified
            ? "percentage"
            : resultAs.GetXAxisLabel();

    public static string GetTableHeader(this Category category, CensusDimensions.ResultAsOptions resultAs) =>
        category == Category.TeachersQualified
            ? "Percent"
            : resultAs.GetTableHeader();

    public static string GetFormattedValue(this Category category, CensusDimensions.ResultAsOptions resultAs, decimal? value) =>
        category == Category.TeachersQualified
            ? value.ToPercent()
            : resultAs.GetFormattedValue(value);
}
