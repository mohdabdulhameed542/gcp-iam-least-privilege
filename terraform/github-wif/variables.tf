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

  validation {
    condition     = can(regex("^[a-z0-9-]{4,32}$", var.provider_id)) && !startswith(var.provider_id, "gcp-")
    error_message = "Use 4 to 32 lowercase letters, digits, or hyphens, without the reserved gcp- prefix."
  }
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

variable "repository_id" {
  description = "Numeric GitHub repository ID allowed to use the service account."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[0-9]+$", var.repository_id))
    error_message = "Provide the numeric GitHub repository ID."
  }
}

variable "service_account_name" {
  description = "Full resource name of the existing service account."
  type        = string
  nullable    = false
}
