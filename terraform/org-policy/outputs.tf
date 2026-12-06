output "policy_names" {
  description = "Policy resource names keyed by constraint."
  value       = { for constraint, policy in google_org_policy_policy.service_account_keys : constraint => policy.name }
}
