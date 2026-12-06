variable "project_id" {
  description = "Project in which to grant the roles."
  type        = string
  nullable    = false
}

variable "group_member" {
  description = "Group principal in IAM member format, including the group: prefix."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^group:[^[:space:]]+$", var.group_member))
    error_message = "Provide an IAM member with the group: prefix."
  }
}

variable "predefined_roles" {
  description = "Predefined roles selected for the group's duties. Do not pass basic roles."
  type        = set(string)
  nullable    = false

  validation {
    condition = length(var.predefined_roles) > 0 && alltrue([
      for role in var.predefined_roles :
      can(regex("^roles/[^/[:space:]]+$", role)) && !contains(["roles/owner", "roles/editor", "roles/viewer"], role)
    ])
    error_message = "Provide at least one predefined role. Owner, Editor, and Viewer are not allowed."
  }
}
