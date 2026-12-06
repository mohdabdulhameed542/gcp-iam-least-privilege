variable "parent" {
  description = "Organization, folder, or project that owns the policies. Prefer the project number for project parents."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^(organizations|folders|projects)/[^/[:space:]]+$", var.parent))
    error_message = "Use organizations/ID, folders/ID, or projects/ID as the policy parent."
  }
}
