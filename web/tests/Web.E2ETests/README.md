# Running Automated End-to-End (E2E) Tests Locally

This guide provides an overview for setting up and running automated E2E tests for the project, aligned with the CI/CD
pipeline setup.
It complements the more detailed instructions already available in [`web/README.md`](../../README.md#end-to-end-tests).

## 🚀 Getting Started

To run the tests locally and ensure they mirror the CI/CD pipeline environment, follow these high-level steps:

### 1. Configure `appsettings.local.json`

Follow the detailed instructions in [`web/README.md`](../../README.md#end-to-end-tests).
Create or update your `appsettings.local.json` file in the `Web.E2ETests` project.

Ensure you:

- Set the correct `"ServiceUrl"` for
  the [automated test environment](https://s198d02-education-benchmarking-fqhxhwdsdyh3cded.a02.azurefd.net)

### 2. Manage Credentials Securely

- **Credentials** (`dfe-signin-test-username` and `dfe-signin-test-password`) are stored securely in Azure DevOps:

  > `Library` → `Automated Tests App Settings`

Fetch any other required variable values from the same library.

### 3. Running the Tests

Once your `appsettings.local.json` is configured, build and run the E2E test project using the following command from
the `web` directory root:

```bash
dotnet test tests/Web.E2ETests -e Serilog__MinimumLevel__Default=Warning
```

As part of a Debug build, the `xunit.runner.json` file will be included with the binaries.
This controls the [maximum parallelism](https://xunit.net/docs/config-xunit-runner-json#maxParallelThreads)
of E2E test runs due to timeout issues when executing the full E2E suite locally.

### 4. Running the Tests against the local dev server

If targeting the local web server with `http://localhost:7095` as the `ServiceUrl` ensure that the console logging is
less verbose to reduce the likelihood of test timeouts. e.g.:

```bash
dotnet run --project src/Web.App -e Serilog__MinimumLevel__Default=Warning
```

Alternatively, run the `Web.App: https:e2e` configuration from Rider IDE.

### 5. Run the sign-in tests locally

Scenarios that require a signed-in user do not use DfE Sign-in. Clicking Sign in signs the user in as the test
organisation chosen by the scenario, using the test-only sign-in enabled by `E2E_TEST_SIGN_IN`.

- **Against the automated test environment (d02):** set `"ServiceUrl"` in `appsettings.local.json` to the d02 URL. The
  environment has `E2E_TEST_SIGN_IN` and `DEPLOYED_ENVIRONMENT=automated-test` set by Terraform.
- **Against a local Web App:** select the `Web.App: https:e2e:sign-in` launch profile (or run
  `dotnet run --project src/Web.App --launch-profile https:e2e:sign-in`) and set `"ServiceUrl"` to
  `https://localhost:7095`. `DEPLOYED_ENVIRONMENT` is not needed in the Development environment. `appsettings.Development.json` sets
  `DISABLE_ORG_CLAIM_CHECK` to `true`, so set it to `false` (e.g. as an environment variable) to exercise the scenarios
  where a user without the right claim is denied.
