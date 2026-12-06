output "granted_roles" {
  description = "Predefined roles managed for the group."
  value       = sort([for grant in google_project_iam_member.replacement : grant.role])
}
