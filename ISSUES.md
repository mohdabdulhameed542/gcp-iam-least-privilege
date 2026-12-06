# Good first issues

## Support folder and organization scope in sa-keys

- Labels: `good first issue`, `enhancement`
- Description: `sa-keys` lists service accounts for one project. Add a `--scope` option that accepts `folders/ID` and `organizations/ID` by listing the projects beneath the scope.
- Acceptance criteria: Fake-client tests cover project, folder, and organization scopes. The README permissions list names the extra permissions needed for project discovery.

## Add an account-level last-authentication column to sa-keys

Service account insights from the Policy Intelligence API describe activity for a whole service account, not for one key. Add an `account_level_last_authentication` column to the key report, filled from those insights and left empty when no insight exists for the account. Every key row of an account repeats that account's value.

Test: use a fake insight client with one account that has two keys, and assert that both rows show the same value in the `account_level_last_authentication` column. List the new permission in the README.

Labels: `good first issue`, `enhancement`

## Test the basic role search query against a live project

Labels: `good first issue`, `tests`

Add an opt-in test, skipped unless an environment variable names a test project:

1. Run the `roles:roles/owner`, `roles:roles/editor`, and `roles:roles/viewer` searches against the project's scope.
2. Resolve the test project's number first, because Cloud Asset Inventory names the project resource by project number, not project ID. From the results, select the project resource, `//cloudresourcemanager.googleapis.com/projects/PROJECT_NUMBER`, and ignore any other resources returned. Assert that a known basic-role grant created for the test is returned, so an empty result cannot pass.
3. Normalize that resource's bindings to (role, member) pairs and compare them with the pairs from the project's own IAM policy. On both sides, compare only the `roles/owner`, `roles/editor` and `roles/viewer` pairs.

Keep credentials and IAM data out of CI.

## Test that CSV and Markdown outputs list the same findings

Run one report against a fake client once with `--format csv` and once with `--format md`, then assert that both outputs contain the same findings.

Labels: `good first issue`, `tests`
