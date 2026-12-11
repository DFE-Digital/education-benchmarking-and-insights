<!-- BEGIN_TF_DOCS -->
## Requirements

| Name | Version |
|------|---------|
| <a name="requirement_terraform"></a> [terraform](#requirement\_terraform) | >= 1.9.8 |
| <a name="requirement_azurerm"></a> [azurerm](#requirement\_azurerm) | 4.81.0 |

## Providers

| Name | Version |
|------|---------|
| <a name="provider_azurerm"></a> [azurerm](#provider\_azurerm) | 4.81.0 |

## Modules

| Name | Source | Version |
|------|--------|---------|
| <a name="module_container_app_custom"></a> [container\_app\_custom](#module\_container\_app\_custom) | ./container_app | n/a |
| <a name="module_container_app_default"></a> [container\_app\_default](#module\_container\_app\_default) | ./container_app | n/a |

## Resources

| Name | Type |
|------|------|
| [azurerm_container_app_environment.main](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/container_app_environment) | resource |
| [azurerm_mssql_firewall_rule.cae-fw-rule](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/mssql_firewall_rule) | resource |
| [azurerm_resource_group.resource-group](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/resource_group) | resource |
| [azurerm_application_insights.application-insights](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/data-sources/application_insights) | data source |
| [azurerm_log_analytics_workspace.application-insights-workspace](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/data-sources/log_analytics_workspace) | data source |
| [azurerm_mssql_server.sql-server](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/data-sources/mssql_server) | data source |

## Inputs

| Name | Description | Type | Default | Required |
|------|-------------|------|---------|:--------:|
| <a name="input_cip-environment"></a> [cip-environment](#input\_cip-environment) | n/a | `any` | n/a | yes |
| <a name="input_environment"></a> [environment](#input\_environment) | n/a | `any` | n/a | yes |
| <a name="input_environment-prefix"></a> [environment-prefix](#input\_environment-prefix) | n/a | `any` | n/a | yes |
| <a name="input_image-name"></a> [image-name](#input\_image-name) | n/a | `any` | n/a | yes |
| <a name="input_location"></a> [location](#input\_location) | n/a | `any` | n/a | yes |
| <a name="input_secondary-location"></a> [secondary-location](#input\_secondary-location) | n/a | `any` | n/a | yes |
| <a name="input_use-secondary-location"></a> [use-secondary-location](#input\_use-secondary-location) | n/a | `any` | n/a | yes |

## Outputs

No outputs.
<!-- END_TF_DOCS -->
