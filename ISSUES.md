# Draft issues

## Test the basic role search query

- Labels: `good first issue`, `tests`
- Description: Exercise `roles:roles/owner`, `roles:roles/editor`, and `roles:roles/viewer` against a test project.
- Acceptance criteria: Add an opt-in test that compares the search results with the project's direct basic-role grants. Keep credentials and IAM data out of CI.

## Cover disabled user-managed keys

- Labels: `good first issue`, `tests`
- Description: Add a fixture that distinguishes disabled and enabled `USER_MANAGED` keys.
- Acceptance criteria: The test verifies both statuses in the report without making API calls or using live key data.

## Test claim argument validation

- Labels: `good first issue`, `tests`
- Description: Cover calls that provide only one of `--mark-claimed` and `--etag`.
- Acceptance criteria: Both incomplete calls fail with a clear usage error before the claim client is called. Tests do not need cloud credentials.
