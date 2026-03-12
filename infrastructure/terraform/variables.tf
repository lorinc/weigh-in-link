variable "project_id" {
  description = "GCP project ID"
  type        = string
}

variable "region" {
  description = "GCP region for resources"
  type        = string
  default     = "us-central1"
}

variable "environment" {
  description = "Environment name (staging or production)"
  type        = string
  validation {
    condition     = contains(["staging", "production"], var.environment)
    error_message = "Environment must be either 'staging' or 'production'."
  }
}

variable "db_tier" {
  description = "Cloud SQL instance tier"
  type        = string
  default     = "db-custom-2-7680"
}

variable "db_availability_type" {
  description = "Cloud SQL availability type"
  type        = string
  default     = "REGIONAL"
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

variable "frontend_min_instances" {
  description = "Minimum number of Cloud Run frontend instances"
  type        = number
  default     = 1
}

variable "frontend_max_instances" {
  description = "Maximum number of Cloud Run frontend instances"
  type        = number
  default     = 100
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

variable "frontend_cpu" {
  description = "CPU allocation for frontend containers"
  type        = string
  default     = "1"
}

variable "frontend_memory" {
  description = "Memory allocation for frontend containers"
  type        = string
  default     = "256Mi"
}

variable "enable_cdn" {
  description = "Enable Cloud CDN"
  type        = bool
  default     = true
}

variable "enable_cloud_armor" {
  description = "Enable Cloud Armor WAF"
  type        = bool
  default     = true
}

variable "alert_email" {
  description = "Email address for alerts"
  type        = string
}

variable "backup_retention_days" {
  description = "Number of days to retain database backups"
  type        = number
  default     = 30
}

variable "enable_point_in_time_recovery" {
  description = "Enable point-in-time recovery for Cloud SQL"
  type        = bool
  default     = true
}

variable "dr_region" {
  description = "Disaster recovery region"
  type        = string
  default     = "us-east1"
}
