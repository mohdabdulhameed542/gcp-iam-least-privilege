output "provider_name" {
  description = "Full workload identity pool provider resource name."
  value       = google_iam_workload_identity_pool_provider.github.name
}

output "repository_principal_set" {
  description = "Principal set for the numeric GitHub repository ID."
  value       = google_service_account_iam_member.github_repository.member
}

output "service_account_name" {
  description = "Full resource name of the service account granted to the repository."
  value       = var.service_account_name
}
