/*
 * December 2026 Commercial Resources refresh - Option 4
 * Source: Review of frameworks - 13.11.26.xlsx (column H); query_data.csv for alert failures.
 * ValidFrom/ValidTo are not explicitly changed.
 *
 * Option 4: Option 1 plus update all 86 redirects not covered by the review.
 * Adds 8, updates 4 reviewed URLs and 86 additional redirect URLs, removes 6 expired frameworks.
 * Options 2 (delete 404) and 3 (replace 404) are included below as commented alternatives.
 * Awaiting: SME approval of redirect destinations and decision on Student transport DPS 404.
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

-- Additional redirects not addressed in Resource 2 (86).
-- Guarded by both Title and the originally observed URL.
UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/hr-people-professional-services/apprenticeships-and-associated-training'
WHERE [Title] = N'Apprenticeships and associated training'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/recruitment-hr-training/apprenticeships-and-associated-training';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/buildings-maintenance/asbestos-inspection-and-removal-services'
WHERE [Title] = N'Asbestos inspection & removal services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/facilities-management-estates/asbestos-inspection-and-removal-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/hr-people-professional-services/audio-visual-solutions'
WHERE [Title] = N'Audio Visual Solutions'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/consultancy-services/audio-visual-solutions';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/ict-business-systems/audio-visual-equipment-and-installation-services'
WHERE [Title] = N'Audio-Visual equipment and installation services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/it/audio-visual-equipment-and-installation-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/finance-legal-insurance/audit-and-financial-services'
WHERE [Title] = N'Audit and financial services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/banking-finance/audit-and-financial-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/classroom-curriculum-office-supplies/books-e-books-and-associated-services'
WHERE [Title] = N'Books, E-books and associated services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/office-education-supplies/books-e-books-and-associated-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/buildings-maintenance/building-cleaning'
WHERE [Title] = N'Building cleaning'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/facilities-management-estates/building-cleaning';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/buildings-maintenance/buildings-internal-fit-out-and-maintenance-dps'
WHERE [Title] = N'Buildings internal fit-out and maintenance  - dynamic purchasing system (DPS)'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/facilities-management-estates/buildings-internal-fit-out-and-maintenance-dps';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/hr-people-professional-services/business-support-services'
WHERE [Title] = N'Business support services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/recruitment-hr-training/business-support-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/buildings-maintenance/cctv-access-solutions-and-security-services'
WHERE [Title] = N'CCTV access solutions and security services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/facilities-management-estates/cctv-access-solutions-and-security-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/buildings-maintenance/cleaning-services'
WHERE [Title] = N'Cleaning services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/facilities-management-estates/cleaning-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/ict-business-systems/cloud-services-ai-data-centre-management-and-transformation-solutions'
WHERE [Title] = N'Cloud services, AI, data centre management and transformation solutions'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/it/cloud-services-ai-data-centre-management-and-transformation-solutions';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/ict-business-systems/communications-solutions'
WHERE [Title] = N'Communications solutions'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/it/communications-solutions';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/ict-business-systems/cyber-security-services-dps'
WHERE [Title] = N'Cyber security services 3 DPS'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/it/cyber-security-services-dps';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/finance-legal-insurance/debt-resolution-services'
WHERE [Title] = N'Debt resolution services Lot 1 only'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/banking-finance/debt-resolution-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy-utilities/energy-for-schools'
WHERE [Title] = N'DfE Energy for Schools'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy/energy-for-schools';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/classroom-curriculum-office-supplies/early-years-furniture'
WHERE [Title] = N'Early years furniture framework'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/office-education-supplies/early-years-furniture';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/hr-people-professional-services/education-professional-services'
WHERE [Title] = N'Education Professional Services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/consultancy-services/education-professional-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy-utilities/education-decarbonisation'
WHERE [Title] = N'Education decarbonisation'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy/education-decarbonisation';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/ict-business-systems/education-management-systems'
WHERE [Title] = N'Education management systems'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/it/education-management-systems';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/hr-people-professional-services/education-services'
WHERE [Title] = N'Education services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/consultancy-services/education-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/buildings-maintenance/electric-vehicle-charging-points-supply-installation-maintenance-and-consultancy'
WHERE [Title] = N'Electric Vehicle Charging Points – Supply, installation, maintenance and consultancy'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/facilities-management-estates/electric-vehicle-charging-points-supply-installation-maintenance-and-consultancy';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/buildings-maintenance/electrical-testing-services'
WHERE [Title] = N'Electrical Testing services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/facilities-management-estates/electrical-testing-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/ict-business-systems/electronic-catering-management-and-payment-solutions'
WHERE [Title] = N'Electronic catering management and payment solutions'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/it/electronic-catering-management-and-payment-solutions';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/hr-people-professional-services/energy-cost-recovery-services'
WHERE [Title] = N'Energy cost recovery services for schools'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/consultancy-services/energy-cost-recovery-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/buildings-maintenance/exterior-building-services-dps'
WHERE [Title] = N'Exterior building services DPS'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/facilities-management-estates/exterior-building-services-dps';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/buildings-maintenance/facilities-supplies'
WHERE [Title] = N'Facilities supplies'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/facilities-management-estates/facilities-supplies';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/finance-legal-insurance/financial-leasing-solutions'
WHERE [Title] = N'Financial leasing solutions'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/banking-finance/financial-leasing-solutions';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/hr-people-professional-services/fire-safety-products-and-services'
WHERE [Title] = N'Fire safety products and services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/consultancy-services/fire-safety-products-and-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy-utilities/fixed-and-flexible-gas'
WHERE [Title] = N'Fixed and flexible electricity and gas frameworks'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy/fixed-and-flexible-gas';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy-utilities/flex-electricity'
WHERE [Title] = N'Flexible electricity'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy/flex-electricity';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy-utilities/flexible-gas-framework'
WHERE [Title] = N'Flexible gas'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy/flexible-gas-framework';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/classroom-curriculum-office-supplies/furniture-and-associated-services'
WHERE [Title] = N'Furniture and associated services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/office-education-supplies/furniture-and-associated-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/buildings-maintenance/grounds-maintenance-services'
WHERE [Title] = N'Grounds maintenance services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/facilities-management-estates/grounds-maintenance-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/hr-people-professional-services/hr-support-services'
WHERE [Title] = N'HR support services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/consultancy-services/hr-support-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/hr-people-professional-services/ict-managed-services-and-consultancy'
WHERE [Title] = N'ICT Managed services & consultancy'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/consultancy-services/ict-managed-services-and-consultancy';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/ict-business-systems/ict-hardware-and-peripherals-equipment'
WHERE [Title] = N'ICT hardware and peripherals equipment'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/it/ict-hardware-and-peripherals-equipment';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/ict-business-systems/ict-network-storage-and-service-solutions'
WHERE [Title] = N'ICT network, storage and service solutions'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/it/ict-network-storage-and-service-solutions';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/ict-business-systems/it-hardware-itad-and-associated-services'
WHERE [Title] = N'IT, hardware, ITAD & associated services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/it/it-hardware-itad-and-associated-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/finance-legal-insurance/insurance-and-associated-services-lot-three-only'
WHERE [Title] = N'Insurance and associated services (Lot 3 only)'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/banking-finance/insurance-and-associated-services-lot-three-only';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/finance-legal-insurance/internal-audit-assurance-and-counter-fraud-investigation-services'
WHERE [Title] = N'Internal audit, assurance and counter fraud investigation services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/banking-finance/internal-audit-assurance-and-counter-fraud-investigation-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy-utilities/led-lighting'
WHERE [Title] = N'LED Lighting'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy/led-lighting';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy-utilities/led-lights'
WHERE [Title] = N'LED Lights'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy/led-lights';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/hr-people-professional-services/gca-language-services'
WHERE [Title] = N'Language services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/consultancy-services/gca-language-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/hr-people-professional-services/language-services'
WHERE [Title] = N'Language translation services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/consultancy-services/language-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/finance-legal-insurance/legal-services'
WHERE [Title] = N'Legal Services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/legal/legal-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/finance-legal-insurance/legal-services-wider-public-sector'
WHERE [Title] = N'Legal services – wider public sector'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/legal/legal-services-wider-public-sector';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/classroom-curriculum-office-supplies/library-resources-software-and-associated-services'
WHERE [Title] = N'Library resources, software and associated services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/office-education-supplies/library-resources-software-and-associated-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy-utilities/low-energy-lighting-dps'
WHERE [Title] = N'Low energy lighting DPS'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy/low-energy-lighting-dps';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy-utilities/mains-gas-espo'
WHERE [Title] = N'Mains gas 2023'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy/mains-gas-espo';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/buildings-maintenance/minor-works-dps-2'
WHERE [Title] = N'Minor works DPS 2'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/facilities-management-estates/minor-works-dps-2';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/ict-business-systems/multifunctional-devices-govprint-hardware-managed-print-provision-digital-workflow-software-services'
WHERE [Title] = N'Multifunctional Devices, GovPrint Hardware, Managed Print Provision and Digital Workflow Software Services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/it/multifunctional-devices-govprint-hardware-managed-print-provision-digital-workflow-software-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/ict-business-systems/mfd-and-associated-products-and-services-including-print-and-design'
WHERE [Title] = N'Multifunctional devices and associated products and services (including print and design)'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/it/mfd-and-associated-products-and-services-including-print-and-design';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/classroom-curriculum-office-supplies/musical-instruments-equipment-and-technology'
WHERE [Title] = N'Musical instruments, equipment and technology'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/office-education-supplies/musical-instruments-equipment-and-technology';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/hr-people-professional-services/npq'
WHERE [Title] = N'National professional qualification (NPQ) courses'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/recruitment-hr-training/npq';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/ict-business-systems/network-connectivity-and-telecommunication-solutions'
WHERE [Title] = N'Network connectivity and telecommunication solutions'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/it/network-connectivity-and-telecommunication-solutions';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/hr-people-professional-services/occupational-health-services'
WHERE [Title] = N'Occupational health services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/consultancy-services/occupational-health-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/buildings-maintenance/pest-control-products-and-services'
WHERE [Title] = N'Pest control products & services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/facilities-management-estates/pest-control-products-and-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/ict-business-systems/photographic-equipment-and-consumables'
WHERE [Title] = N'Photographic equipment and consumables'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/it/photographic-equipment-and-consumables';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/buildings-maintenance/playground-fitness-and-sports-facilities-and-leisure-facilities'
WHERE [Title] = N'Playground, fitness and sports facilities and leisure facilities'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/facilities-management-estates/playground-fitness-and-sports-facilities-and-leisure-facilities';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/classroom-curriculum-office-supplies/print-marketplace-2'
WHERE [Title] = N'Print Marketplace 2'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/office-education-supplies/print-marketplace-2';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/classroom-curriculum-office-supplies/promotional-merchandise'
WHERE [Title] = N'Promotional merchandise'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/office-education-supplies/promotional-merchandise';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/buildings-maintenance/property-refurbishment-maintenance-and-management'
WHERE [Title] = N'Property refurbishment, maintenance and management'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/facilities-management-estates/property-refurbishment-maintenance-and-management';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/ict-business-systems/records-information-management'
WHERE [Title] = N'Records information management'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/it/records-information-management';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/finance-legal-insurance/rpa'
WHERE [Title] = N'Risk protection arrangement – alternative to commercial insurance'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/banking-finance/rpa';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/classroom-curriculum-office-supplies/sensory-equipment-and-associated-services'
WHERE [Title] = N'Sensory equipment and associated services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/office-education-supplies/sensory-equipment-and-associated-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/classroom-curriculum-office-supplies/signs-and-associated-services'
WHERE [Title] = N'Signs and associated services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/office-education-supplies/signs-and-associated-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/ict-business-systems/software-application-solutions-dps'
WHERE [Title] = N'Software application solutions - dynamic purchasing system (DPS)'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/it/software-application-solutions-dps';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/ict-business-systems/software-products-and-associated-services'
WHERE [Title] = N'Software products & associated services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/it/software-products-and-associated-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy-utilities/solar-photovoltaic'
WHERE [Title] = N'Solar photovoltaic'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy/solar-photovoltaic';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/buildings-maintenance/specialist-professional-services'
WHERE [Title] = N'Specialist professional services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/facilities-management-estates/specialist-professional-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/buildings-maintenance/sports-facilities-installation-refurbishment-and-maintenance'
WHERE [Title] = N'Sports facilities installation, refurbishment and maintenance'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/facilities-management-estates/sports-facilities-installation-refurbishment-and-maintenance';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/finance-legal-insurance/staff-absence-protection-and-reimbursement-services'
WHERE [Title] = N'Staff absence protection and reimbursement services 2025'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/banking-finance/staff-absence-protection-and-reimbursement-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/classroom-curriculum-office-supplies/stationery-paper-and-education-supplies'
WHERE [Title] = N'Stationery, paper and education supplies'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/office-education-supplies/stationery-paper-and-education-supplies';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/hr-people-professional-services/supply-teachers'
WHERE [Title] = N'Supply Teachers and Education Recruitment'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/recruitment-hr-training/supply-teachers';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy-utilities/supply-and-installation-of-solar-pv'
WHERE [Title] = N'Supply and installation of Solar PV'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy/supply-and-installation-of-solar-pv';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy-utilities/energy-ancillary'
WHERE [Title] = N'Supply of energy 2'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy/energy-ancillary';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy-utilities/supply-of-mains-gas'
WHERE [Title] = N'Supply of mains gas'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy/supply-of-mains-gas';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/ict-business-systems/sustainable-hardware-asset-recycling-and-data-destruction'
WHERE [Title] = N'Sustainable hardware, asset recycling and data destruction'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/it/sustainable-hardware-asset-recycling-and-data-destruction';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/ict-business-systems/technology-products-and-associated-services-2'
WHERE [Title] = N'Technology products and associated services 2'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/it/technology-products-and-associated-services-2';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/buildings-maintenance/total-cleaning-service-solutions'
WHERE [Title] = N'Total cleaning service solutions'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/facilities-management-estates/total-cleaning-service-solutions';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/hr-people-professional-services/training-learning-and-development-managed-services'
WHERE [Title] = N'Training, learning and development managed services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/recruitment-hr-training/training-learning-and-development-managed-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy-utilities/utilities-supply-services'
WHERE [Title] = N'Utilities supplies and services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/energy/utilities-supply-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/buildings-maintenance/waste-management-services'
WHERE [Title] = N'Waste management services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/facilities-management-estates/waste-management-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/buildings-maintenance/water-wastewater-and-ancillary-services'
WHERE [Title] = N'Water, wastewater and ancillary services'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/facilities-management-estates/water-wastewater-and-ancillary-services';

UPDATE [dbo].[CommercialResources]
SET [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/buildings-maintenance/wheelie-bin-containers-and-kerbside-recycling-containers'
WHERE [Title] = N'Wheelie bin containers and kerbside recycling containers'
  AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/facilities-management-estates/wheelie-bin-containers-and-kerbside-recycling-containers';

-- Alternative A: delete the outstanding 404 (Option 2). Disabled.
-- DELETE FROM [dbo].[CommercialResources]
-- WHERE [Title] = N'Student transport DPS'
--   AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/transport/transport';

-- Alternative B: replace the outstanding 404 (Option 3). Disabled.
-- TODO (SME): Confirm the replacement URL for Student transport DPS.
-- UPDATE [dbo].[CommercialResources]
-- SET [Url] = N'<TODO_APPROVED_REPLACEMENT_URL>'
-- WHERE [Title] = N'Student transport DPS'
--   AND [Url] = N'https://get-help-buying-for-schools.education.gov.uk/categories/transport/transport';

COMMIT TRANSACTION;
