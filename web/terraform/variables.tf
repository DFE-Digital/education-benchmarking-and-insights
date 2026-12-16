variable "environment" {}
variable "cip-environment" {}
variable "environment-prefix" {}
variable "location" {}
variable "redirect-app-service-provision" {}
variable "shutter-app-service-provision" {}
variable "shutter-app-service-enabled" {}

# noinspection TfIncorrectVariableType
variable "configuration" {
  type = map(object({
    sku_name                       = string
    zone_balancing_enabled         = bool
    worker_count                   = number
    front_door_profile_sku_name    = string
    front_door_waf_policy_sku_name = string
    waf_mode                       = string
    features = object({
      HighExecutivePay                  = optional(bool, true)
      SchoolSpendingPrioritiesSsrCharts = optional(bool, true)
      CfrItSpendBreakdown               = optional(bool, true)
      News                              = optional(bool, false)
      TrustItSpendBreakdown             = optional(bool, true)
      FbisForTrust                      = optional(bool, true)
      LocalAuthorityHomepageV2          = optional(bool, true)
      KS4ProgressBanding                = optional(bool, true)
      KS4ProgressBandingSchoolHome      = optional(bool, true)
      SeniorLeadership                  = optional(bool, true)
      HighNeedsBenchmarking             = optional(bool, true)
      SchoolComparisonFilter            = optional(bool, true)
      LocalAuthorityRiskIndicators      = optional(bool, true)
      Attainment8                       = optional(bool, false)
      SchoolCensusSsrCharts             = optional(bool, false)
    })
    CacheOptions = object({
      ReturnYears = object({
        SlidingExpiration  = number
        AbsoluteExpiration = number
      })
      CommercialResources = object({
        SlidingExpiration  = number
        AbsoluteExpiration = number
      })
      Banners = object({
        SlidingExpiration  = number
        AbsoluteExpiration = number
      })
    })
    ClarityOptions = object({
      ProjectId = optional(string)
    })
    DISABLE_ORG_CLAIM_CHECK = optional(bool, false)
  }))
  default = {
    development = {
      sku_name                       = "B1"
      zone_balancing_enabled         = false
      worker_count                   = 1
      front_door_profile_sku_name    = "Standard_AzureFrontDoor"
      front_door_waf_policy_sku_name = "Standard_AzureFrontDoor"
      waf_mode                       = "Detection"
      features = {
        News                         = true,
        KS4ProgressBanding           = false,
        KS4ProgressBandingSchoolHome = false,
        Attainment8                  = true,
        SchoolCensusSsrCharts        = true
      },
      CacheOptions = {
        ReturnYears = {
          SlidingExpiration  = 10
          AbsoluteExpiration = 60
        },
        CommercialResources = {
          SlidingExpiration  = 10
          AbsoluteExpiration = 60
        },
        Banners = {
          SlidingExpiration  = 10
          AbsoluteExpiration = 60
        }
      },
      ClarityOptions = {
        ProjectId = "ycebn7ial9"
      },
      DISABLE_ORG_CLAIM_CHECK = true
    }
    automated-test = {
      sku_name                       = "B1"
      zone_balancing_enabled         = false
      worker_count                   = 1
      front_door_profile_sku_name    = "Standard_AzureFrontDoor"
      front_door_waf_policy_sku_name = "Standard_AzureFrontDoor"
      waf_mode                       = "Detection"
      features = {
        News                         = true,
        KS4ProgressBanding           = false,
        KS4ProgressBandingSchoolHome = false,
        Attainment8                  = true,
        SchoolCensusSsrCharts        = true
      },
      CacheOptions = {
        ReturnYears = {
          SlidingExpiration  = 10
          AbsoluteExpiration = 60
        },
        CommercialResources = {
          SlidingExpiration  = 10
          AbsoluteExpiration = 60
        },
        Banners = {
          SlidingExpiration  = 10
          AbsoluteExpiration = 60
        }
      },
      ClarityOptions = {}
    }
    test = {
      sku_name                       = "P0v3"
      zone_balancing_enabled         = false
      worker_count                   = 1
      front_door_profile_sku_name    = "Standard_AzureFrontDoor"
      front_door_waf_policy_sku_name = "Standard_AzureFrontDoor"
      waf_mode                       = "Prevention"
      features = {
        News                         = true,
        KS4ProgressBanding           = false,
        KS4ProgressBandingSchoolHome = false,
        Attainment8                  = true,
        SchoolCensusSsrCharts        = true
      },
      CacheOptions = {
        ReturnYears = {
          SlidingExpiration  = 10
          AbsoluteExpiration = 60
        },
        CommercialResources = {
          SlidingExpiration  = 10
          AbsoluteExpiration = 60
        },
        Banners = {
          SlidingExpiration  = 10
          AbsoluteExpiration = 60
        }
      },
      ClarityOptions = {
        ProjectId = "ycx3zpgwd7"
      },
      DISABLE_ORG_CLAIM_CHECK = true
    }
    feature = {
      sku_name                       = "B1"
      zone_balancing_enabled         = false
      worker_count                   = 1
      front_door_profile_sku_name    = "Standard_AzureFrontDoor"
      front_door_waf_policy_sku_name = "Standard_AzureFrontDoor"
      waf_mode                       = "Detection"
      features = {
        News                         = true,
        KS4ProgressBanding           = false,
        KS4ProgressBandingSchoolHome = false,
        Attainment8                  = true,
        SchoolCensusSsrCharts        = true
      },
      CacheOptions = {
        ReturnYears = {
          SlidingExpiration  = 10
          AbsoluteExpiration = 60
        },
        CommercialResources = {
          SlidingExpiration  = 10
          AbsoluteExpiration = 60
        },
        Banners = {
          SlidingExpiration  = 10
          AbsoluteExpiration = 60
        }
      },
      ClarityOptions          = {},
      DISABLE_ORG_CLAIM_CHECK = true
    }
    pre-production = {
      sku_name                       = "P0v3"
      zone_balancing_enabled         = false
      worker_count                   = 1
      front_door_profile_sku_name    = "Standard_AzureFrontDoor"
      front_door_waf_policy_sku_name = "Standard_AzureFrontDoor"
      waf_mode                       = "Detection"
      features = {
      }
      CacheOptions = {
        ReturnYears = {
          SlidingExpiration  = 10
          AbsoluteExpiration = 60
        },
        CommercialResources = {
          SlidingExpiration  = 10
          AbsoluteExpiration = 60
        },
        Banners = {
          SlidingExpiration  = 10
          AbsoluteExpiration = 60
        }
      },
      ClarityOptions = {
        ProjectId = "yg0ezglmfi"
      }
    }
    production = {
      sku_name                       = "P1v3"
      zone_balancing_enabled         = false
      worker_count                   = 1
      front_door_profile_sku_name    = "Premium_AzureFrontDoor"
      front_door_waf_policy_sku_name = "Premium_AzureFrontDoor"
      waf_mode                       = "Prevention"
      features = {
      },
      CacheOptions = {
        ReturnYears = {
          SlidingExpiration  = 10
          AbsoluteExpiration = 60
        },
        CommercialResources = {
          SlidingExpiration  = 10
          AbsoluteExpiration = 60
        },
        Banners = {
          SlidingExpiration  = 10
          AbsoluteExpiration = 60
        }
      },
      ClarityOptions = {
        ProjectId = "ycx4gt7lq2"
      }
    }
  }
}

variable "dfe-signin" {}
