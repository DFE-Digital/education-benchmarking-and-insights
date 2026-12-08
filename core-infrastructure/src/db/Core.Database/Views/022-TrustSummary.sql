DROP VIEW IF EXISTS VW_TrustSummary
GO

CREATE VIEW VW_TrustSummary
AS
SELECT t.CompanyNumber,
       t.TrustName,
       CONVERT(float, f.TotalPupils)    AS TotalPupils,
       CONVERT(float, s.SchoolsInTrust) AS SchoolsInTrust,
       -- Adds a lowercased TrustName column to support case-insensitive sorting in Azure Search.
       -- This field is included in the TrustIndex for optional use in the 'orderBy' field of the POST body
       -- for consumers such as the POST /api/trusts/search endpoint.
       -- This avoids relying on Azure Search normalizers, which are still in public preview as of April 2025.
       -- See: https://learn.microsoft.com/en-us/azure/search/search-normalizers
       LOWER(t.TrustName)               AS TrustNameSortable
FROM dbo.Trust t
    LEFT JOIN dbo.Parameters p
        ON p.Name = N'CurrentYear'
    LEFT JOIN dbo.TrustFinancial f
        ON f.RunType = N'default'
       AND f.RunId = p.Value
       AND f.CompanyNumber = t.CompanyNumber
    OUTER APPLY (
        SELECT COUNT(d.URN) AS SchoolsInTrust
        FROM dbo.School s2
            LEFT JOIN dbo.Financial d
                ON d.RunType = N'default'
               AND d.RunId = p.Value
               AND d.URN = s2.URN
        WHERE s2.TrustCompanyNumber = t.CompanyNumber
        HAVING COUNT(s2.URN) > 0
    ) s;
GO
