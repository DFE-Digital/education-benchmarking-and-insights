terraform {
  required_version = ">= 1.9.8"
  required_providers {
    azurerm = {

      source = "hashicorp/azurerm"

      version = "= 4.36.0"

    }
    azapi = {
      source  = "azure/azapi"
      version = "= 2.5.0"
    }
    mssql = {
      source  = "betr-io/mssql"
      version = "0.3.1"
    }
  }
}
