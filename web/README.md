# Web

This is the main front-end website project. This project will consume the output of the front-end components project via
NPM.

This is an MVC web app written in C#. It's main purpose is to provide proxy authentication/authorisation services, along
with any static pages that need serving

## Module Context

The `web` module is the primary user-facing portal for the Education Benchmarking and Insights platform.

### Tech Stack

- **Backend:** .NET 10 (ASP.NET Core MVC)
- **Frontend:** Vue 3 (Composition API), Pinia, TypeScript, Vite, GOV.UK Frontend.
- **Communication:** Typed `HttpClient` wrappers for backend Azure Function APIs.
- **Caching:** `IMemoryCache` (local) and `StackExchange.Redis` (distributed).

### Sub-Project Boundaries

- **`Web.App`**: Core application (Controllers, domain logic, Vue assets).
- **`Web.Identity`**: Authentication and DfE Sign-in (OIDC) integration.
- **`Web.Redirect`**: legacy or vanity URL redirections.
- **`Web.Shutter`**: Maintenance mode and outages.

## Development Standards

- **Surgical Updates**: Changes should be localized to the specific sub-project (`Web.App`, `Web.Identity`, etc.) and follow the established folder structure.
- **Frontend Build Execution**: C# compilation is not enough for UI changes. Frontend assets (`AssetSrc`) must be built via `npm run build` (which triggers `vite` and `gulp`) to populate the `wwwroot` directory.
- **Caching Strategy**: API responses that are static or slow to change MUST be cached using `IMemoryCache` (or Redis) within the Service layer to optimize performance and reduce backend load.
- **GOV.UK Consistency**: All UI elements MUST adhere to the GOV.UK Design System. Use GOV.UK Frontend classes exclusively for layout and typography.
- **Type Safety**: New C# code should have `Nullable` enabled. TypeScript should avoid `any` and use interfaces/types defined in `types/`.
- **Validation**: Form validation must be implemented using `FluentValidation` on the server and mirrored with GOV.UK-styled error summaries.
- **Accessibility**: All pages must pass WCAG 2.2 AA standards, verified by `Web.A11yTests`.

## Anti-Patterns

- **Fat Controllers**: Avoid placing complex business logic or data transformation directly in Controller actions. Use Services.
- **State Duplication**: Do not duplicate state management. Use server-side state (Session/TempData) for page-to-page navigation and Pinia purely for complex, isolated client-side interactions on a single page.
- **Hard-coded URLs**: Never hard-code API or internal URLs. Use `IUriBuilder` or configuration-based resolution.
- **Manual DOM Manipulation**: Avoid using jQuery or raw JS for UI updates. Use Vue 3 for complex client-side state.
- **Direct API Secrets**: Never store API keys in code or `appsettings.json`. Use Azure Key Vault or Environment Variables.

## Prerequisites

1. Install .NET 10 SDK
2. Install Visual Studio 2022 Professional (with C#, Node and Azure Workflows) or Rider 2024
3. ADO private artefact access to install published Front-end components package
4. Install Node 22 (if necessary, use nvm to switch to this version with `nvm use 22`)
5. Clone the project `git clone https://github.com/DFE-Digital/education-benchmarking-and-insights.git`

> **Note:** Ensure that, if cloning to a DfE user area, the root folder is outside any of the 'OneDrive' folders to
> prevent 'too long path name' errors at build time.

## Getting started

### Run the Web App locally

#### Secret storage

In a console window:

1. Navigate to the `Web.App` project root
2. Run `dotnet user-secrets init` to initialise secrets in the directory

> Note: If there is already a `<UserSecretsId>` setting in the `Web.App` project file then `dotnet user-secrets init`
> will fail. This is because the dotnet tool thinks the user secrets has already been initialised. To avoid this
> run `dotnet user-secrets set "PLACEHOLDER" "PLACEHOLDER".` This will create a `secrets.json` file in the folder
> location
>
described [in Microsoft docs](https://learn.microsoft.com/en-us/aspnet/core/security/app-secrets?view=aspnetcore-8.0&tabs=linux#how-the-secret-manager-tool-works).
> At this point `secrets.json` can be updated manually with the settings described below.

#### Platform APIs

If you are running the Platform APIs locally then no further configuration required; ensure the API port configuration
matches that in `appsettings.Development.json` in the root of `Web.App`.

However, if you are using deployed instances of the Platform APIs then having initialised the secret storage add the
following section to `secrets.json`, with URLs and keys obtained from Key Vault.

```json
{
  "Apis":
  {
    "Insight":
    {
      "Url": "[INSERT URL VALUE]",
      "Key": "[INSERT KEY VALUE]"
    },
    "Benchmark":
    {
      "Url": "[INSERT URL VALUE]",
      "Key": "[INSERT KEY VALUE]"
    },
    "LocalAuthorityFinances":
    {
      "Url": "[INSERT URL VALUE]",
      "Key": "[INSERT KEY VALUE]"
    },
    "NonFinancial":
    {
      "Url": "[INSERT URL VALUE]",
      "Key": "[INSERT KEY VALUE]"
    },
    "ChartRendering":
    {
      "Url": "[INSERT URL VALUE]",
      "Key": "[INSERT KEY VALUE]"
    },
    "Content":
    {
      "Url": "[INSERT URL VALUE]",
      "Key": "[INSERT KEY VALUE]"
    }
  }
}
```

##### Features

Feature flags may also be defined in the `FeatureManagement` section:

| Name                                | Purpose                                                                                                                            |
|-------------------------------------|------------------------------------------------------------------------------------------------------------------------------------|
| `HighExecutivePay`                  | Toggles the High Executive Pay feature, which affects the Trust to Trust comparison page                                           |
| `SchoolSpendingPrioritiesSsrCharts` | Replaces the client rendered React/Recharts-derived charts on the School Spending Priorities page with server side rendered charts |
| `CfrItSpendBreakdown`               | Displays IT spend within subcategories as submitted in CFRs from 2024-5 onwards                                                    |
| `News`                              | Displays news article pages, index and footer link                                                                                 |
| `TrustItSpendBreakdown`             | Displays IT spend in Trust-Trust benchmarking as submitted in BFRs from 2024-5 onwards                                             |
| `FbisForTrust`                      | Toggles the Financial Benchmarking and Insights Summary for multi academy Trusts                                                   |
| `LocalAuthorityHomepageV2`          | Toggles the alternative Local Authority home page                                                                                  |
| `KS4ProgressBanding`                | Displays KS4 progress bandings on cost comparison and workforce comparison pages                                                   |
| `KS4ProgressBandingSchoolHome`      | Displays KS4 progress bandings on School homepage                                                                                  |
| `SeniorLeadership`                  | Displays Benchmark senior leadership group page                                                                                  |
| `HighNeedsBenchmarking`             | Toggles the alternative Local Authority High Needs benchmarking with separate EHCP and High Needs spending pages, including filters                                                                                  |
| `SchoolComparisonFilter`                  | Toggles the alternative School Benchmark Spending page with filters |
| `Attainment8`                  | Displays Attainment 8 information on cost comparison, workforce comparison and school homepage  |

#### CacheOptions

In-memory cache is used in the web app for the current return years, commercial resources and page notification banners.

Cache options can be set in the `CacheOptions` section. Currently defaults to the below values (in minutes), these can
be amended when running locally if desired by adding the following to `secrets.json` and setting the values as required.
The cache for each type may also be bypassed by setting `"Disabled": true`.

```json
{
  "CacheOptions":
  {
    "ReturnYears": {
      "SlidingExpiration": 10,
      "AbsoluteExpiration": 60
    },
    "CommercialResources": {
      "SlidingExpiration": 10,
      "AbsoluteExpiration": 60
    },
    "Banners": {
      "SlidingExpiration": 10,
      "AbsoluteExpiration": 60
    }
  }
}
```

#### DfE Sign-in (DSI) authentication

Having initialised the secret storage, add the following section to `secrets.json`:

```json
{
  "DFESignInSettings":
  {
    "APISecret": "[INSERT API SECRET VALUE]",
    "APIUri": "[INSERT URL VALUE]",
    "Audience": "[INSERT AUDIENCE VALUE]",
    "CallbackPath": "[INSERT PATH VALUE]",
    "ClientID": "[INSERT ID VALUE]",
    "ClientSecret": "[INSERT SECRET VALUE]",
    "Issuer": "[INSERT SECRET VALUE]",
    "MetadataAddress": "[INSERT URL VALUE]",
    "SignedOutCallbackPath": "[INSERT PATH VALUE]",
    "SignOutUri": "[INSERT URL VALUE]",
    "SignInUri": "[INSERT URL VALUE]"
  }
}
```

#### Web Assets

Having initialised the secret storage, add the following section to `secrets.json`:

```json
{
  "WebAssets":
  {
    "FilesBaseUrl": "https://front-door-endpoint.a02.azurefd.net/files",
    "ImagesBaseUrl": "https://front-door-endpoint.a02.azurefd.net/images"
  }
}
```

In deployed environments the requests are routed to Blob storage and these URLs are relative paths.
Locally these can be any absolute URL, but it may be sensible to point to a dev environment that will resolve to blob
storage via the custom routing configuration. Leaving as the default value of the local development storage account
(`http://127.0.0.1:10000/devstoreaccount1`) will return `403 AuthorizationFailure` unless the emulator has otherwise
been [configured](https://learn.microsoft.com/en-us/azure/storage/common/storage-connect-azurite) to allow anonymous
access.

#### Environment variables

The following optional environment variables may also be set to control the behaviour of the web app:

| Name                      | Purpose                                                              |
|---------------------------|----------------------------------------------------------------------|
| `DISABLE_ORG_CLAIM_CHECK` | Skips the Organisation Claim check in `SchoolAuthorizationAttribute` |
| `E2E_TEST_SIGN_IN` | Replaces DfE Sign-in with the test-only handler in `Web.App.TestSignIn`, for the automated test environment only. The test selects an organisation via the `e2e-sign-in-organisation` cookie or `organisation` query string. The app refuses to start unless `DEPLOYED_ENVIRONMENT` is `automated-test` or `ASPNETCORE_ENVIRONMENT` is `Development`, or if combined with the production DSI metadata host. |
| `DEPLOYED_ENVIRONMENT` | Terraform environment name, set on deployed apps. Used to allow `E2E_TEST_SIGN_IN` outside Development in `automated-test` only. |

#### Build the front-end assets

To use the GOV.UK Design System, progressive enhancements and front-end components locally:

- Browse to
  the [private package repository](https://dfe-ssp.visualstudio.com/s198-DfE-Benchmarking-service/_artifacts/feed/education-benchmarking) >
  '[Connect to Feed](https://dfe-ssp.visualstudio.com/s198-DfE-Benchmarking-service/_artifacts/feed/education-benchmarking/connect)' >
  npm >
  and follow the _instructions for using a Personal Access Token to authenticate_
- Navigate to the root of the Web APP `.\web\src\Web.App`
- Install the required packages `npm i`
- Run the gulp script to build ssas and copy assets `npm run build`

> **NOTE**: When using a PAT to authenticate with npm, ensure the old domain `dfe-ssp.visualstudio.com` is used instead
> of `dev.azure.com` so that it matches the paths present in package.lock.json. Otherwise, you may receive `401` errors
> when attempting an `npm i`.

> **💡 Tip**: To find the location of your user `.npmrc` file use the `npm config -ls l` command.

For more information on managing the progressive enhancements please refer to
the [documented feature](../docs/content/reference/platform-and-web/progressive-enhancements.md).

##### Bypass ADO auth

If authentication with ADO is not possible with a PAT the `front-end` assets may still be resolved by copying from
`front-end-components` locally using one of the `copy-js` scripts in that project's root. To enable `npm i` to succeed
remove or empty the `.npmrc` file, remove `front-end` from `package.json` and delete `package-lock.json`. Running
`npm run build` should then succeed.

##### Develop the front-end Vue components

Once the above steps have been completed, run the dev server to launch the component playground:

- `npm run dev`

This will launch the component playground at `http://localhost:5173/AssetSrc/ts/index.html` along with the Vue dev
tools.

> **💡 Tip**: To ensure the Vue dev tools accurately label the components in the playground, set a `defineOptions()`
> block in the `.vue` file for each directly imported component, e.g.: `defineOptions({ name: "ChartActions" })`.

#### Run the application

- From `.\web\src\Web.App` execute:

```bat
dotnet run
```

- or debug using Visual Studio, VS Code, Rider or your preferred IDE
- Then browse to `https://localhost:7095/`

### Running tests

Tests will run when creating new Pull Requests and when code is merged into the main branch.

#### Unit Tests

From the root of the `web` run

```bat
dotnet test tests\Web.Tests
```

#### Integration Tests

From the root of the `web` run

```bat
dotnet test tests\Web.Integration.Tests
```

#### End-to-end Tests

Add the following configuration in `appsetings.local.json` in the root of `Web.E2ETests`

```json
{
  "ServiceUrl": "[INSERT URL OF SERVICE UNDER TEST]",
  "Headless": false,
  "OutputPageResponse": true,
  "Authentication": {
    "Username": "<DSI_USERNAME>",
    "Password": "<DSI_PASSWORD>"
  },
  "Permissions": ["clipboard-read"]
}
```

From the root of the `web` run

```bat
dotnet test tests\Web.E2ETests
```

Scenarios behind sign-in use the test-only sign-in (`E2E_TEST_SIGN_IN`) in place of DfE Sign-in. See [Run the sign-in tests locally](./tests/Web.E2ETests/README.md#5-run-the-sign-in-tests-locally).

See [E2E README](./tests/Web.E2ETests/README.md) for more details.

#### Accessibility Tests

Add the following configuration in `appsettings.local.json` in the root of `Web.A11yTests`

```json
{
  "ServiceUrl": "[INSERT URL OF SERVICE UNDER TEST]",
  "Headless" : true,
  "SchoolUrn" : "[INSERT SCHOOL URN]",
  "TrustCompanyNo" : "[INSERT TRUST COMPANY NO]",
  "Impacts" : ["critical",  "serious", "moderate", "minor"],
  "PlanYear" : [INSERT PLAN YEAR],
  "NewsSlug": "[INSERT SLUG OF PUBLISHED NEWS ARTICLE]",
  "Benchmark": {
    "Host": "[INSERT URL OF BENCHMARK API]",
    "Key": "[INSERT BENCHMARK API KEY]"
  },
  "Authentication": {
    "Username": "[INSERT DSI USERNAME]",
    "Password": "[INSERT DSI PASSWORD]"
  }
}
```

From the root of the `web` run

```bat
dotnet test tests\Web.A11yTests
```

_Playwright is used for end-to-end and accessibility testing which opens a browser and navigates like a user._

> **NOTE:** Running _all_ accessibility tests locally using DSI credentials that are not configured to be able to access
> the
> school defined in config will result in test failures for those in the `CustomData` and `FinancialPlanning` xUnit
> categories
> unless the feature flag `DisableOrganisationClaimCheck` has been set to `true`. To skip these tests use the following
> filter:

```bat
dotnet test tests\Web.A11yTests --filter "Category!=CustomData&Category!=FinancialPlanning"
```

## 🧹 Managing code formatting

The solution uses [EditorConfig](https://editorconfig.org/) to manage code formatting using a set of rules agreed
by the development team. ReSharper/Rider first applies its
[DotSettings](https://www.jetbrains.com/help/resharper/Sharing_Configuration_Options.html) config, then the EditorConfig
settings, plus any local (uncommitted) user-defined settings. To prevent duplication of settings files in the repo
only use `DotSettings` for custom dictionary entries, or those rules that should take priority and instead use
`.editorconfig` file for the formatting settings. When editing settings in Rider the option to merge into
`.editorconfig` is under `Save ▽` > `.editorconfig`.

The `dotnet format` command can be used to apply the settings to the code base using the `.editorconfig` file.
This is also performed automatically by the CI/CD pipeline. In ReSharper/Rider, the solution context menu item
`Reformat and Cleanup...` may be used to apply the settings using the layering order above. This may also be achieved
in the IDE at a project or file level or via the keyboard shortcut `Ctrl+E, C`.

- **Markdown & Pre-commit:** Markdown files are linted via [pre-commit hooks](../docs/content/how-to/development-and-workflow/pre-commit-hooks.md). Developers are encouraged to install pre-commit locally to catch these issues before pushing.
