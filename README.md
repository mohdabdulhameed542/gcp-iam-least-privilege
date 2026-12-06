# GCP IAM Least Privilege

This repository reports basic IAM roles, service account keys, and IAM role recommendations. It includes separate Terraform roots for narrower grants, GitHub federation, and key restrictions so you can review each change before rollout.

## Quickstart

From the repository root, create a virtual environment and configure Application Default Credentials:

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt -e .
gcloud auth application-default login
```

Run the reports against a project you can read:

```sh
gcp-iam-lp basic-roles --scope projects/my-project --fail-on-findings
gcp-iam-lp sa-keys --project my-project
gcp-iam-lp recommendations --project my-project
```

`--format` selects the report format and `--output` selects the destination. With `--fail-on-findings`, the CLI writes the report and exits with status `2` if there are findings or `0` if there are none. Successful reports exit with status `0` by default.

`basic-roles` runs three Cloud Asset Inventory queries using `roles:roles/owner`, `roles:roles/editor`, and `roles:roles/viewer`. [Search for IAM allow policies](https://docs.cloud.google.com/asset-inventory/docs/search-allow-policies)

The `recommendations` report lists proposed removals, including any binding condition and target resource. It labels unfamiliar removal formats as `unparsed`. To mark a recommendation claimed, pass both `--mark-claimed NAME` and `--etag ETAG` using the full name and current etag from the report. Claiming changes only the recommendation state.

Initialize and plan each Terraform root separately from the repository root. Replace the placeholder values with your project, group, GitHub IDs, and service account.

```sh
terraform -chdir=terraform/org-policy init
terraform -chdir=terraform/org-policy plan -var='parent=projects/000000000000'

terraform -chdir=terraform/least-privilege-bindings init
terraform -chdir=terraform/least-privilege-bindings plan \
  -var='project_id=my-project' \
  -var='group_member=group:team@example.com' \
  -var='predefined_roles=["roles/compute.viewer"]'

terraform -chdir=terraform/github-wif init
terraform -chdir=terraform/github-wif plan \
  -var='project_id=my-project' \
  -var='repository_owner_id=000000000000' \
  -var='repository_id=000000000000' \
  -var='service_account_name=projects/my-project/serviceAccounts/deploy@my-project.iam.gserviceaccount.com'
```

The example grants read access to Compute Engine resources. Select the narrowest roles that cover the group's duties. For a project policy parent, use the numeric project number.

For an existing `github-wif` configuration, replace `repository` with `repository_id` and rename `service_account_id` to `service_account_name`. The root outputs `provider_name`, `repository_principal_set`, and `service_account_name`.

## Requirements and permissions

Use Python 3.12 or newer, the Google Cloud CLI for login, and Terraform 1.6 or newer for the Terraform roots. All roots pin `hashicorp/google` to `8.12.0`. The federation root needs a GitHub repository and an existing service account.

- `basic-roles` requires `cloudasset.assets.searchAllIamPolicies` on the requested scope. Cloud Asset Viewer (`roles/cloudasset.viewer`) includes it. [Cloud Asset Inventory roles and permissions](https://docs.cloud.google.com/asset-inventory/docs/roles-permissions)
- `sa-keys` requires `iam.serviceAccounts.list` to list project service accounts and `iam.serviceAccountKeys.list` to list their keys. View Service Accounts (`roles/iam.serviceAccountViewer`) includes both. Service Account Key Admin (`roles/iam.serviceAccountKeyAdmin`) and Security Reviewer (`roles/iam.securityReviewer`) also include the key-list permission. [IAM roles and permissions](https://docs.cloud.google.com/iam/docs/roles-permissions/iam)
- `recommendations` requires `recommender.iamPolicyRecommendations.list`, included in IAM Recommender Viewer (`roles/recommender.iamViewer`). Marking a recommendation claimed requires `recommender.iamPolicyRecommendations.update`, included in IAM Recommender Admin (`roles/recommender.iamAdmin`). [Recommender roles and permissions](https://docs.cloud.google.com/iam/docs/roles-permissions/recommender), [Review and apply role recommendations](https://docs.cloud.google.com/policy-intelligence/docs/review-apply-role-recommendations)

## Design

- `least-privilege-bindings` adds individual project IAM members while preserving other grants. [Manage access to resources](https://docs.cloud.google.com/iam/docs/manage-access-other-resources)
- `github-wif` restricts the provider to the configured GitHub owner and repository IDs. It grants service account access through `attribute.repository_id`, which stays stable across repository renames. The `attribute.repository` mapping retains the repository name for reference. [Federation for deployment pipelines](https://docs.cloud.google.com/iam/docs/workload-identity-federation-with-deployment-pipelines), [Principal identifiers](https://docs.cloud.google.com/iam/docs/principal-identifiers)
- `org-policy` blocks new service account key creation and upload at the supplied parent. These constraints apply to new keys. [Managed key restrictions](https://docs.cloud.google.com/resource-manager/docs/organization-policy/restricting-service-accounts)

Follow the [remediation order](docs/remediation.md) before applying changes.

See [references](docs/sources.md) for the APIs and Terraform resources used here.
