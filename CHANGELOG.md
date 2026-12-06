# Changelog

Notable changes are documented here.

## [0.1.0] - 2026-12-06

### Added

- CLI reports for basic roles, service account keys, and IAM recommendations, with optional recommendation claim marking.
- `--fail-on-findings` exits with status `3` when a report contains findings. API errors print `error: <message>` to stderr and exit with `1`.
- Recommendation reports show the recommender subtype, removals, additions, target resources, and conditions. Unknown operation formats are labeled `unparsed`.
- Basic-role searches use the Cloud Asset Inventory `roles:` query field; deleted members are reported as `deleted:<type>`.
- CSV output neutralizes cells that begin with formula characters.
- Terraform roots for predefined group grants, GitHub federation by numeric repository ID, and managed service account key restrictions.
- Python and Terraform CI checks, setup instructions, and a staged remediation guide.
