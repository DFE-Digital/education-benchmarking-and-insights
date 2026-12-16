/*
 * December 2026 Commercial Resources refresh - Option 3
 * Source: Review of frameworks - 13.11.26.xlsx (column H); query_data.csv for alert failures.
 * ValidFrom/ValidTo are not explicitly changed.
 *
 * Option 3: Option 1 plus a proposed replacement for the outstanding 404 resource.
 * Adds 8, updates 4 URLs, removes 6 expired frameworks; the additional 404 update is disabled until a URL is supplied.
 * Awaiting: SME-approved replacement URL for Student transport DPS; replace TODO and uncomment the UPDATE.
 */

BEGIN TRANSACTION;

-- Add new frameworks (8).
INSERT INTO [dbo].[CommercialResources] ([Title], [Url], [Category], [SubCategory])
SELECT v.Title, v.Url, v.Category, v.SubCategory
FROM (VALUES
    (N'Outsourced Catering Services (Lot 1 - Education only)', N'https://www.espo.org/outsourced-catering-services-and-procurement-support-704-26.html', N'["Catering staff and supplies"]', N'["Catering supplies"]'),
    (N'Employee Benefits and Services', N'https://get-help-buying-for-schools.education.gov.uk/categories/hr-people-professional-services/employee-benefits-and-services', N'["Non-educational support staff and services"]', N'["Professional services (non-curriculum)"]'),
    (N'Learning and Training Services', N'https://www.gca.gov.uk/agreements/RM6219', N'["Non-educational support staff and services"]', N'["Staff development and training"]'),
    (N'Legal Services 2', N'https://www.procurementservices.co.uk/our-solutions/frameworks/people-professional/legal-services-2', N'["Non-educational support staff and services"]', N'["Professional services (non-curriculum)"]'),
    (N'Electric Vehicle Infrastructure & Associated Services', N'https://get-help-buying-for-schools.education.gov.uk/categories/energy-utilities/electric-vehicle-infrastructure-and-associated-services', N'["Other costs"]', N'["Special facilities"]'),
    (N'Engineering Inspection and Insurance Services', N'https://get-help-buying-for-schools.education.gov.uk/categories/buildings-maintenance/engineering-inspection-and-insurance-services', N'["Premises staff and services"]', N'["Other occupation costs"]'),
    (N'Heavy and Light catering equipment, supply, maintenance and kitchen design', N'https://get-help-buying-for-schools.education.gov.uk/categories/buildings-maintenance/heavy-and-light-catering-equipment-supply-maintenance-and-kitchen-design', N'["Premises staff and services"]', N'["Maintenance of premises"]'),
    (N'Electricity & Ancillary Services', N'https://www.ypo.co.uk/frameworks-home/900624#documents', N'["Utilities"]', N'["Energy"]')
) AS v(Title, Url, Category, SubCategory)
WHERE NOT EXISTS (SELECT 1 FROM [dbo].[CommercialResources] AS cr WHERE cr.Title = v.Title);

-- Update existing framework URLs (4).
UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/buildings-maintenance/fm-workplace-services-dps'
WHERE [Title] = N'Facilities management and workplace services DPS';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/buildings-maintenance/building-in-use-support-services-dps'
WHERE [Title] = N'Building in use - support services DPS';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/buildings-maintenance/estates-and-facilities-professional-services-dps'
WHERE [Title] = N'Estates and facilities professional services (DPS)';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy-utilities/electricity-supply-espo'
WHERE [Title] = N'Electricity (for supply during 2024-2028)';

-- Remove expired frameworks (6).
DELETE FROM [dbo].[CommercialResources]
WHERE [Title] IN (
    N'G-Cloud 14',
    N'Food and drink - framework',
    N'Print books',
    N'HR, payroll and employee screening services',
    N'Grounds maintenance & associated services',
    N'Temporary and semi-permanent buildings'
);

-- TODO (SME): Confirm the replacement URL for Student transport DPS.
-- UPDATE [dbo].[CommercialResources]
-- SET [Url] = N'<TODO_APPROVED_REPLACEMENT_URL>'
-- WHERE [Title] = N'Student transport DPS'
--   AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/transport/transport';

COMMIT TRANSACTION;
