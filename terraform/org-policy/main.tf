locals {
  key_constraints = toset([
    "iam.managed.disableServiceAccountKeyCreation",
    "iam.managed.disableServiceAccountKeyUpload",
  ])
}

resource "google_org_policy_policy" "service_account_keys" {
  for_each = local.key_constraints

  parent = var.parent
  name   = "${var.parent}/policies/${each.key}"

  spec {
    rules {
      enforce = "TRUE"
    }
  }
}
