variable "project_id" {
  description = "Project that owns the workload identity pool."
  type        = string
  nullable    = false
}

variable "pool_id" {
  description = "Workload identity pool ID."
  type        = string
  nullable    = false
  default     = "github-actions"

  validation {
    condition     = can(regex("^[a-z0-9-]{4,32}$", var.pool_id)) && !startswith(var.pool_id, "gcp-")
    error_message = "Use 4 to 32 lowercase letters, digits, or hyphens, without the reserved gcp- prefix."
  }
}

variable "provider_id" {
  description = "Workload identity pool provider ID."
  type        = string
  nullable    = false
  default     = "github"
}

variable "repository_owner_id" {
  description = "Numeric GitHub repository owner ID allowed by the provider."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[0-9]+$", var.repository_owner_id))
    error_message = "Provide the numeric GitHub repository owner ID."
  }
}

variable "repository" {
  description = "Single GitHub repository allowed to use the service account, in OWNER/REPO form."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[^/[:space:]]+/[^/[:space:]]+$", var.repository))
    error_message = "Provide the repository in OWNER/REPO form."
  }
}

variable "service_account_id" {
  description = "Full resource name of the existing service account."
  type        = string
  nullable    = false
}
