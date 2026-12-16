<!-- BEGIN_TF_DOCS -->
## Requirements

| Name | Version |
|------|---------|
| <a name="requirement_terraform"></a> [terraform](#requirement\_terraform) | >= 1.9.8 |
| <a name="requirement_azapi"></a> [azapi](#requirement\_azapi) | = 2.14.0 |
| <a name="requirement_azurerm"></a> [azurerm](#requirement\_azurerm) | = 4.81.0 |

## Providers

| Name | Version |
|------|---------|
| <a name="provider_azapi"></a> [azapi](#provider\_azapi) | 2.14.0 |
| <a name="provider_azurerm"></a> [azurerm](#provider\_azurerm) | 4.81.0 |
| <a name="provider_random"></a> [random](#provider\_random) | 3.9.1 |

## Modules

No modules.

## Resources

| Name | Type |
|------|------|
| [azapi_update_resource.data-front-door-origin-group-authentication](https://registry.terraform.io/providers/azure/azapi/2.14.0/docs/resources/update_resource) | resource |
| [azurerm_application_insights_web_test.web_app_test](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/application_insights_web_test) | resource |
| [azurerm_cdn_frontdoor_custom_domain.web-app-custom-domain](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/cdn_frontdoor_custom_domain) | resource |
| [azurerm_cdn_frontdoor_custom_domain_association.web-app-custom-domain](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/cdn_frontdoor_custom_domain_association) | resource |
| [azurerm_cdn_frontdoor_endpoint.web-app-front-door-endpoint](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/cdn_frontdoor_endpoint) | resource |
| [azurerm_cdn_frontdoor_firewall_policy.web-app-front-door-waf](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/cdn_frontdoor_firewall_policy) | resource |
| [azurerm_cdn_frontdoor_origin.web-app-front-door-origin-app-service](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/cdn_frontdoor_origin) | resource |
| [azurerm_cdn_frontdoor_origin.web-app-front-door-origin-shutter](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/cdn_frontdoor_origin) | resource |
| [azurerm_cdn_frontdoor_origin.web-app-front-door-origin-web-assets](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/cdn_frontdoor_origin) | resource |
| [azurerm_cdn_frontdoor_origin_group.web-app-front-door-origin-group](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/cdn_frontdoor_origin_group) | resource |
| [azurerm_cdn_frontdoor_origin_group.web-assets-front-door-origin-group](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/cdn_frontdoor_origin_group) | resource |
| [azurerm_cdn_frontdoor_profile.web-app-front-door-profile](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/cdn_frontdoor_profile) | resource |
| [azurerm_cdn_frontdoor_route.web-app-front-door-route](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/cdn_frontdoor_route) | resource |
| [azurerm_cdn_frontdoor_route.web-assets-front-door-route](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/cdn_frontdoor_route) | resource |
| [azurerm_cdn_frontdoor_security_policy.web-app-front-door-security-policy](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/cdn_frontdoor_security_policy) | resource |
| [azurerm_cosmosdb_account.session-cache-account](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/cosmosdb_account) | resource |
| [azurerm_cosmosdb_sql_container.session-cache-container](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/cosmosdb_sql_container) | resource |
| [azurerm_cosmosdb_sql_database.session-cache-database](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/cosmosdb_sql_database) | resource |
| [azurerm_cosmosdb_sql_role_assignment.app-service-cache](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/cosmosdb_sql_role_assignment) | resource |
| [azurerm_key_vault_access_policy.keyvault_policy](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/key_vault_access_policy) | resource |
| [azurerm_key_vault_secret.data-web-storage-connection-string](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/key_vault_secret) | resource |
| [azurerm_key_vault_secret.dfe-signin-api-secret](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/key_vault_secret) | resource |
| [azurerm_key_vault_secret.dfe-signin-client-secret](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/key_vault_secret) | resource |
| [azurerm_key_vault_secret.session-cache-account-connection-string](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/key_vault_secret) | resource |
| [azurerm_key_vault_secret.web-assets-storage-endpoint](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/key_vault_secret) | resource |
| [azurerm_linux_web_app.shutter](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/linux_web_app) | resource |
| [azurerm_monitor_diagnostic_setting.front-door-analytics](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/monitor_diagnostic_setting) | resource |
| [azurerm_monitor_diagnostic_setting.redirect-diagnostics](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/monitor_diagnostic_setting) | resource |
| [azurerm_monitor_diagnostic_setting.shutter-diagnostics](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/monitor_diagnostic_setting) | resource |
| [azurerm_monitor_diagnostic_setting.web-assets-storage-blob](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/monitor_diagnostic_setting) | resource |
| [azurerm_resource_group.resource-group](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/resource_group) | resource |
| [azurerm_role_assignment.front-door-profile-web-assets-storage-reader](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/role_assignment) | resource |
| [azurerm_role_assignment.orchestrator_to_webassets](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/role_assignment) | resource |
| [azurerm_service_plan.education-benchmarking-asp](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/service_plan) | resource |
| [azurerm_service_plan.redirect-asp](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/service_plan) | resource |
| [azurerm_service_plan.shutter-asp](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/service_plan) | resource |
| [azurerm_storage_account.data-source-storage](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/storage_account) | resource |
| [azurerm_storage_account.web-assets-storage](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/storage_account) | resource |
| [azurerm_storage_account_queue_properties.data-source-storage-queue-properties](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/storage_account_queue_properties) | resource |
| [azurerm_storage_container.return-container](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/storage_container) | resource |
| [azurerm_storage_container.web-asset-container](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/storage_container) | resource |
| [azurerm_windows_web_app.education-benchmarking-as](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/windows_web_app) | resource |
| [azurerm_windows_web_app.redirect](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/windows_web_app) | resource |
| [random_uuid.guidgen](https://registry.terraform.io/providers/hashicorp/random/latest/docs/resources/uuid) | resource |
| [random_uuid.idgen](https://registry.terraform.io/providers/hashicorp/random/latest/docs/resources/uuid) | resource |
| [azurerm_application_insights.application-insights](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/data-sources/application_insights) | data source |
| [azurerm_key_vault.key-vault](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/data-sources/key_vault) | data source |
| [azurerm_key_vault_secret.benchmark-api-host](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/data-sources/key_vault_secret) | data source |
| [azurerm_key_vault_secret.benchmark-api-key](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/data-sources/key_vault_secret) | data source |
| [azurerm_key_vault_secret.chart-rendering-api-host](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/data-sources/key_vault_secret) | data source |
| [azurerm_key_vault_secret.chart-rendering-api-key](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/data-sources/key_vault_secret) | data source |
| [azurerm_key_vault_secret.content-api-host](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/data-sources/key_vault_secret) | data source |
| [azurerm_key_vault_secret.content-api-key](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/data-sources/key_vault_secret) | data source |
| [azurerm_key_vault_secret.insight-api-host](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/data-sources/key_vault_secret) | data source |
| [azurerm_key_vault_secret.insight-api-key](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/data-sources/key_vault_secret) | data source |
| [azurerm_key_vault_secret.local-authority-api-host](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/data-sources/key_vault_secret) | data source |
| [azurerm_key_vault_secret.local-authority-api-key](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/data-sources/key_vault_secret) | data source |
| [azurerm_key_vault_secret.school-api-host](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/data-sources/key_vault_secret) | data source |
| [azurerm_key_vault_secret.school-api-key](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/data-sources/key_vault_secret) | data source |
| [azurerm_key_vault_secret.trust-api-host](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/data-sources/key_vault_secret) | data source |
| [azurerm_key_vault_secret.trust-api-key](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/data-sources/key_vault_secret) | data source |
| [azurerm_log_analytics_workspace.application-insights-workspace](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/data-sources/log_analytics_workspace) | data source |
| [azurerm_subnet.web-app-subnet](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/data-sources/subnet) | data source |
| [azurerm_windows_function_app.orchestrator-fa](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/data-sources/windows_function_app) | data source |

## Inputs

| Name | Description | Type | Default | Required |
|------|-------------|------|---------|:--------:|
| <a name="input_cip-environment"></a> [cip-environment](#input\_cip-environment) | n/a | `any` | n/a | yes |
| <a name="input_configuration"></a> [configuration](#input\_configuration) | noinspection TfIncorrectVariableType | <pre>map(object({<br/>    sku_name                       = string<br/>    zone_balancing_enabled         = bool<br/>    worker_count                   = number<br/>    front_door_profile_sku_name    = string<br/>    front_door_waf_policy_sku_name = string<br/>    waf_mode                       = string<br/>    features = object({<br/>      HighExecutivePay                  = optional(bool, true)<br/>      SchoolSpendingPrioritiesSsrCharts = optional(bool, true)<br/>      CfrItSpendBreakdown               = optional(bool, true)<br/>      News                              = optional(bool, false)<br/>      TrustItSpendBreakdown             = optional(bool, true)<br/>      FbisForTrust                      = optional(bool, true)<br/>      LocalAuthorityHomepageV2          = optional(bool, true)<br/>      KS4ProgressBanding                = optional(bool, true)<br/>      KS4ProgressBandingSchoolHome      = optional(bool, true)<br/>      SeniorLeadership                  = optional(bool, true)<br/>      HighNeedsBenchmarking             = optional(bool, true)<br/>      SchoolComparisonFilter            = optional(bool, true)<br/>      LocalAuthorityRiskIndicators      = optional(bool, true)<br/>      Attainment8                       = optional(bool, false)<br/>      SchoolCensusSsrCharts             = optional(bool, false)<br/>    })<br/>    CacheOptions = object({<br/>      ReturnYears = object({<br/>        SlidingExpiration  = number<br/>        AbsoluteExpiration = number<br/>      })<br/>      CommercialResources = object({<br/>        SlidingExpiration  = number<br/>        AbsoluteExpiration = number<br/>      })<br/>      Banners = object({<br/>        SlidingExpiration  = number<br/>        AbsoluteExpiration = number<br/>      })<br/>    })<br/>    ClarityOptions = object({<br/>      ProjectId = optional(string)<br/>    })<br/>    DISABLE_ORG_CLAIM_CHECK = optional(bool, false)<br/>  }))</pre> | <pre>{<br/>  "automated-test": {<br/>    "CacheOptions": {<br/>      "Banners": {<br/>        "AbsoluteExpiration": 60,<br/>        "SlidingExpiration": 10<br/>      },<br/>      "CommercialResources": {<br/>        "AbsoluteExpiration": 60,<br/>        "SlidingExpiration": 10<br/>      },<br/>      "ReturnYears": {<br/>        "AbsoluteExpiration": 60,<br/>        "SlidingExpiration": 10<br/>      }<br/>    },<br/>    "ClarityOptions": {},<br/>    "features": {<br/>      "Attainment8": true,<br/>      "KS4ProgressBanding": false,<br/>      "KS4ProgressBandingSchoolHome": false,<br/>      "News": true,<br/>      "SchoolCensusSsrCharts": true<br/>    },<br/>    "front_door_profile_sku_name": "Standard_AzureFrontDoor",<br/>    "front_door_waf_policy_sku_name": "Standard_AzureFrontDoor",<br/>    "sku_name": "B1",<br/>    "waf_mode": "Detection",<br/>    "worker_count": 1,<br/>    "zone_balancing_enabled": false<br/>  },<br/>  "development": {<br/>    "CacheOptions": {<br/>      "Banners": {<br/>        "AbsoluteExpiration": 60,<br/>        "SlidingExpiration": 10<br/>      },<br/>      "CommercialResources": {<br/>        "AbsoluteExpiration": 60,<br/>        "SlidingExpiration": 10<br/>      },<br/>      "ReturnYears": {<br/>        "AbsoluteExpiration": 60,<br/>        "SlidingExpiration": 10<br/>      }<br/>    },<br/>    "ClarityOptions": {<br/>      "ProjectId": "ycebn7ial9"<br/>    },<br/>    "DISABLE_ORG_CLAIM_CHECK": true,<br/>    "features": {<br/>      "Attainment8": true,<br/>      "KS4ProgressBanding": false,<br/>      "KS4ProgressBandingSchoolHome": false,<br/>      "News": true,<br/>      "SchoolCensusSsrCharts": true<br/>    },<br/>    "front_door_profile_sku_name": "Standard_AzureFrontDoor",<br/>    "front_door_waf_policy_sku_name": "Standard_AzureFrontDoor",<br/>    "sku_name": "B1",<br/>    "waf_mode": "Detection",<br/>    "worker_count": 1,<br/>    "zone_balancing_enabled": false<br/>  },<br/>  "feature": {<br/>    "CacheOptions": {<br/>      "Banners": {<br/>        "AbsoluteExpiration": 60,<br/>        "SlidingExpiration": 10<br/>      },<br/>      "CommercialResources": {<br/>        "AbsoluteExpiration": 60,<br/>        "SlidingExpiration": 10<br/>      },<br/>      "ReturnYears": {<br/>        "AbsoluteExpiration": 60,<br/>        "SlidingExpiration": 10<br/>      }<br/>    },<br/>    "ClarityOptions": {},<br/>    "DISABLE_ORG_CLAIM_CHECK": true,<br/>    "features": {<br/>      "Attainment8": true,<br/>      "KS4ProgressBanding": false,<br/>      "KS4ProgressBandingSchoolHome": false,<br/>      "News": true,<br/>      "SchoolCensusSsrCharts": true<br/>    },<br/>    "front_door_profile_sku_name": "Standard_AzureFrontDoor",<br/>    "front_door_waf_policy_sku_name": "Standard_AzureFrontDoor",<br/>    "sku_name": "B1",<br/>    "waf_mode": "Detection",<br/>    "worker_count": 1,<br/>    "zone_balancing_enabled": false<br/>  },<br/>  "pre-production": {<br/>    "CacheOptions": {<br/>      "Banners": {<br/>        "AbsoluteExpiration": 60,<br/>        "SlidingExpiration": 10<br/>      },<br/>      "CommercialResources": {<br/>        "AbsoluteExpiration": 60,<br/>        "SlidingExpiration": 10<br/>      },<br/>      "ReturnYears": {<br/>        "AbsoluteExpiration": 60,<br/>        "SlidingExpiration": 10<br/>      }<br/>    },<br/>    "ClarityOptions": {<br/>      "ProjectId": "yg0ezglmfi"<br/>    },<br/>    "features": {},<br/>    "front_door_profile_sku_name": "Standard_AzureFrontDoor",<br/>    "front_door_waf_policy_sku_name": "Standard_AzureFrontDoor",<br/>    "sku_name": "P0v3",<br/>    "waf_mode": "Detection",<br/>    "worker_count": 1,<br/>    "zone_balancing_enabled": false<br/>  },<br/>  "production": {<br/>    "CacheOptions": {<br/>      "Banners": {<br/>        "AbsoluteExpiration": 60,<br/>        "SlidingExpiration": 10<br/>      },<br/>      "CommercialResources": {<br/>        "AbsoluteExpiration": 60,<br/>        "SlidingExpiration": 10<br/>      },<br/>      "ReturnYears": {<br/>        "AbsoluteExpiration": 60,<br/>        "SlidingExpiration": 10<br/>      }<br/>    },<br/>    "ClarityOptions": {<br/>      "ProjectId": "ycx4gt7lq2"<br/>    },<br/>    "features": {},<br/>    "front_door_profile_sku_name": "Premium_AzureFrontDoor",<br/>    "front_door_waf_policy_sku_name": "Premium_AzureFrontDoor",<br/>    "sku_name": "P1v3",<br/>    "waf_mode": "Prevention",<br/>    "worker_count": 1,<br/>    "zone_balancing_enabled": false<br/>  },<br/>  "test": {<br/>    "CacheOptions": {<br/>      "Banners": {<br/>        "AbsoluteExpiration": 60,<br/>        "SlidingExpiration": 10<br/>      },<br/>      "CommercialResources": {<br/>        "AbsoluteExpiration": 60,<br/>        "SlidingExpiration": 10<br/>      },<br/>      "ReturnYears": {<br/>        "AbsoluteExpiration": 60,<br/>        "SlidingExpiration": 10<br/>      }<br/>    },<br/>    "ClarityOptions": {<br/>      "ProjectId": "ycx3zpgwd7"<br/>    },<br/>    "DISABLE_ORG_CLAIM_CHECK": true,<br/>    "features": {<br/>      "Attainment8": true,<br/>      "KS4ProgressBanding": false,<br/>      "KS4ProgressBandingSchoolHome": false,<br/>      "News": true,<br/>      "SchoolCensusSsrCharts": true<br/>    },<br/>    "front_door_profile_sku_name": "Standard_AzureFrontDoor",<br/>    "front_door_waf_policy_sku_name": "Standard_AzureFrontDoor",<br/>    "sku_name": "P0v3",<br/>    "waf_mode": "Prevention",<br/>    "worker_count": 1,<br/>    "zone_balancing_enabled": false<br/>  }<br/>}</pre> | no |
| <a name="input_dfe-signin"></a> [dfe-signin](#input\_dfe-signin) | n/a | `any` | n/a | yes |
| <a name="input_environment"></a> [environment](#input\_environment) | n/a | `any` | n/a | yes |
| <a name="input_environment-prefix"></a> [environment-prefix](#input\_environment-prefix) | n/a | `any` | n/a | yes |
| <a name="input_location"></a> [location](#input\_location) | n/a | `any` | n/a | yes |
| <a name="input_redirect-app-service-provision"></a> [redirect-app-service-provision](#input\_redirect-app-service-provision) | n/a | `any` | n/a | yes |
| <a name="input_shutter-app-service-enabled"></a> [shutter-app-service-enabled](#input\_shutter-app-service-enabled) | n/a | `any` | n/a | yes |
| <a name="input_shutter-app-service-provision"></a> [shutter-app-service-provision](#input\_shutter-app-service-provision) | n/a | `any` | n/a | yes |

## Outputs

No outputs.
<!-- END_TF_DOCS -->
