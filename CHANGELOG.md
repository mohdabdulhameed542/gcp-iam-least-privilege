# Changelog

Notable changes are documented here.

## [Unreleased]

- Added `--fail-on-findings` to exit with status `2` when a report contains findings.
- Updated basic-role searches to use Cloud Asset Inventory's `roles:` query field.
- IAM recommendation reports include binding removals, their target resources, and any conditions. Unknown removal formats are labeled `unparsed`.
- GitHub federation matches numeric repository IDs and validates pool and provider IDs. The service account input is now `service_account_name`.
- Aligned the documented Python requirement with 3.12, listed the CLI's IAM permissions, and switched the example grant to Compute Viewer.

## [0.1.0] - 2026-12-06

### Added

- CLI reports for basic roles, service account keys, and IAM recommendations, with optional recommendation claim marking.
- Terraform roots for predefined group grants, GitHub federation, and managed service account key restrictions.
- Python and Terraform CI checks, setup instructions, and a staged remediation guide.
