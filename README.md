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
gcp-iam-lp basic-roles --scope projects/example-project
gcp-iam-lp sa-keys --project example-project
gcp-iam-lp recommendations --project example-project
```

`--format` selects the report format and `--output` selects the destination. To mark a recommendation claimed, pass both `--mark-claimed NAME` and `--etag ETAG` to `recommendations`. Use the full name and current etag from the report. Claiming changes recommendation state; it does not apply the recommendation.

Initialize and plan each Terraform root separately. Run these examples from the repository root. Replace `example-project` with a project you can use. Supply the actual group member and service account resource name when prompted.

```sh
terraform -chdir=terraform/org-policy init
terraform -chdir=terraform/org-policy plan -var='parent=projects/example-project'

terraform -chdir=terraform/least-privilege-bindings init
terraform -chdir=terraform/least-privilege-bindings plan \
  -var='project_id=example-project' \
  -var='predefined_roles=["roles/compute.admin"]'

terraform -chdir=terraform/github-wif init
terraform -chdir=terraform/github-wif plan -var='project_id=example-project'
```

The predefined role in the example is for a group that needs Compute administration. Select the narrowest roles that cover the group's actual duties; do not use the example role as a default. For federation, supply the numeric GitHub owner ID and a repository in `OWNER/REPO` form. For a project policy parent, prefer the numeric project number because the API returns it even when a project ID is accepted in the request.

## Requirements and permissions

Use Python 3.10 or newer, the Google Cloud CLI for login, and Terraform 1.6 or newer for the Terraform roots. All roots pin `hashicorp/google` to `8.12.0`. CLI reports and live Terraform plans need a real Google Cloud account and target resources. The federation root also needs a real GitHub repository and an existing service account. The Terraform read and write permission sets are not verified here; review them separately before planning or applying.

- `basic-roles`: `cloudasset.assets.searchAllIamPolicies` on the requested scope, with the `cloud-platform` OAuth scope. `iam.roles.get` is also required if you view or filter by role permissions. See the [Cloud Asset Inventory method reference](https://docs.cloud.google.com/asset-inventory/docs/reference/rest/v1/TopLevel/searchAllIamPolicies).
- `sa-keys`: uses the [service account key list method](https://docs.cloud.google.com/iam/docs/reference/rest/v1/projects.serviceAccounts.keys/list). The exact permissions for project service account discovery and key listing were not verified here.
- `recommendations`: the [list method](https://docs.cloud.google.com/recommender/docs/reference/rest/v1/projects.locations.recommenders.recommendations/list) requires `recommender.iamPolicyRecommendations.list`. The [role recommendation guide](https://docs.cloud.google.com/policy-intelligence/docs/review-apply-role-recommendations) lists `iam.roles.get`, `iam.roles.list`, `recommender.iamPolicyRecommendations.get`, `recommender.iamPolicyRecommendations.list`, `recommender.iamPolicyInsights.get`, `recommender.iamPolicyInsights.list`, `recommender.iamPolicyLateralMovementInsights.get`, and `recommender.iamPolicyLateralMovementInsights.list` for viewing recommendations and insights. The guide lists `recommender.iamPolicyRecommendations.update` for the apply or dismiss workflow; the exact claim-only permission was not verified separately. The CLI does not perform the IAM policy write in the apply workflow.

## Design

The CLI separates policy search, key inventory, and recommendation review. Recommendations are evidence for a change, not instructions to execute without review. See [Google's guidance on basic roles](https://docs.cloud.google.com/iam/docs/roles-overview) and the [role recommendation overview](https://docs.cloud.google.com/policy-intelligence/docs/role-recommendations-overview).

The Terraform roots manage different changes:

- `least-privilege-bindings` adds individual [project IAM members](https://raw.githubusercontent.com/hashicorp/terraform-provider-google/main/website/docs/r/google_project_iam.html.markdown). It does not revoke a basic role or replace other principals' grants.
- `github-wif` restricts the provider to a numeric GitHub owner ID and grants one repository principal set access to the selected service account. The repository grant matches a name, so review it on rename, deletion, or reuse. See [federation for deployment pipelines](https://docs.cloud.google.com/iam/docs/workload-identity-federation-with-deployment-pipelines) and [principal identifiers](https://docs.cloud.google.com/iam/docs/principal-identifiers).
- `org-policy` enforces the two [managed key restrictions](https://docs.cloud.google.com/resource-manager/docs/organization-policy/restricting-service-accounts) at the supplied parent. Neither restriction removes existing keys.

Follow the [remediation order](docs/remediation.md) before applying changes.

## Limitations

The CLI reports only and never edits IAM policies. Optional claim marking is its only write, and it changes recommendation state rather than IAM. Terraform is a separate change path.

The inferred `policy:roles/owner` form needs testing against the live search API. The [query guide](https://docs.cloud.google.com/asset-inventory/docs/searching-iam-policies) documents `roles:roles/owner` as a direct role match. CI does not run against a live organization and does not run Terraform plans or applies.
