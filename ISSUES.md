# Draft issues

## Test the basic role search query

- Labels: `good first issue`, `tests`
- Description: Check the inferred `policy:roles/owner` query against the documented direct role match, `roles:roles/owner`.
- Acceptance criteria: Provide an opt-in check against a controlled project, document what the check compares, and keep live credentials and findings out of CI.

## Cover disabled user-managed keys

- Labels: `good first issue`, `tests`
- Description: Add a fixture that distinguishes disabled and enabled `USER_MANAGED` keys.
- Acceptance criteria: The test verifies both statuses in the report without making API calls or using live key data.

## Verify key-report permissions

- Labels: `good first issue`, `documentation`
- Description: Identify the permissions needed to discover project service accounts and list their keys.
- Acceptance criteria: Cite the API references for both calls and replace the README's unverified permission note with exact permission names where confirmed.

## Test claim argument validation

- Labels: `good first issue`, `tests`
- Description: Cover calls that provide only one of `--mark-claimed` and `--etag`.
- Acceptance criteria: Both incomplete calls fail with a clear usage error before the claim client is called. Tests do not need cloud credentials.
