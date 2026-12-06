# Good first issues

## Support folder and organization scope in sa-keys

- Labels: `good first issue`, `enhancement`
- Description: `sa-keys` lists service accounts for one project. Add a `--scope` option that accepts `folders/ID` and `organizations/ID` by listing the projects beneath the scope.
- Acceptance criteria: Fake-client tests cover project, folder, and organization scopes. The README permissions list names the extra permissions needed for project discovery.

## Add last-used data from service account insights

- Labels: `good first issue`, `enhancement`
- Description: Key reports show age and expiry but not when a key was last used. Read the service account insights from the Policy Intelligence API and add a `last_used` column.
- Acceptance criteria: The column is empty when no insight exists. Tests use fake insight objects, and the README lists the new permission.

## Test the basic role search query against a live project

- Labels: `good first issue`, `tests`
- Description: Exercise `roles:roles/owner`, `roles:roles/editor`, and `roles:roles/viewer` against a test project.
- Acceptance criteria: Add an opt-in test, skipped unless an environment variable names a project, that compares the search results with the project's direct basic-role grants. Keep credentials and IAM data out of CI.

## Show IAM conditions in basic-roles output

- Labels: `good first issue`, `enhancement`
- Description: Bindings with an IAM condition currently appear the same as unconditional bindings. Add a `condition` column holding the condition expression.
- Acceptance criteria: A fake binding with a condition appears with its expression in Markdown and CSV output. Unconditional bindings leave the column empty.
