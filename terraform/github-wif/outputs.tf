output "provider_name" {
  description = "Full workload identity pool provider resource name."
  value       = google_iam_workload_identity_pool_provider.github.name
}
