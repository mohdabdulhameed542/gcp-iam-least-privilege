# A member adds one principal without replacing other members. A binding owns
# the full member list for its role; a policy owns the entire project policy.
# Do not manage the same role with an authoritative binding.
resource "google_project_iam_member" "replacement" {
  for_each = var.predefined_roles

  project = var.project_id
  role    = each.value
  member  = var.group_member
}
