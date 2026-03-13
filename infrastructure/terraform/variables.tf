variable "project_id" {
  description = "GCP project ID"
  type        = string
}

variable "region" {
  description = "GCP region for resources"
  type        = string
  default     = "europe-west1"
}

variable "environment" {
  description = "Environment name (staging or production)"
  type        = string
  validation {
    condition     = contains(["staging", "production"], var.environment)
    error_message = "Environment must be either 'staging' or 'production'."
  }
}

variable "backend_min_instances" {
  description = "Minimum number of Cloud Run backend instances"
  type        = number
  default     = 2
}

variable "backend_max_instances" {
  description = "Maximum number of Cloud Run backend instances"
  type        = number
  default     = 200
}

variable "backend_cpu" {
  description = "CPU allocation for backend containers"
  type        = string
  default     = "2"
}

variable "backend_memory" {
  description = "Memory allocation for backend containers"
  type        = string
  default     = "512Mi"
}

variable "alert_email" {
  description = "Email address for alerts"
  type        = string
}

variable "billing_account" {
  description = "GCP billing account ID (format: XXXXXX-XXXXXX-XXXXXX)"
  type        = string
}
