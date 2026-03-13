variable "project_id" {
  description = "GCP project ID"
  type        = string
}

variable "billing_account" {
  description = "GCP billing account ID"
  type        = string
}

variable "environment" {
  description = "Environment name"
  type        = string
}

variable "alert_email" {
  description = "Email address for budget alerts"
  type        = string
}

variable "budget_amount" {
  description = "Monthly budget amount in EUR"
  type        = number
  default     = 10
}

variable "alert_thresholds" {
  description = "Budget alert thresholds as percentages (e.g., [0.25, 0.50])"
  type        = list(number)
  default     = [0.25, 0.50]
}

# Notification channel for budget alerts
resource "google_monitoring_notification_channel" "budget_email" {
  display_name = "Budget Alert Email - ${var.environment}"
  type         = "email"
  
  labels = {
    email_address = var.alert_email
  }
}

# Budget with alerts at 25% and 50%
resource "google_billing_budget" "monthly_budget" {
  billing_account = var.billing_account
  display_name    = "Monthly Budget - ${var.environment} (${var.budget_amount} EUR)"
  
  budget_filter {
    projects = ["projects/${var.project_id}"]
    
    # Filter by environment label if you tag resources
    # labels = {
    #   environment = var.environment
    # }
  }
  
  amount {
    specified_amount {
      currency_code = "EUR"
      units         = tostring(var.budget_amount)
    }
  }
  
  # Alert at specified thresholds
  dynamic "threshold_rules" {
    for_each = var.alert_thresholds
    content {
      threshold_percent = threshold_rules.value
      spend_basis       = "CURRENT_SPEND"
    }
  }
  
  # Also alert at 100% forecasted spend
  threshold_rules {
    threshold_percent = 1.0
    spend_basis       = "FORECASTED_SPEND"
  }
  
  # Send notifications to email
  all_updates_rule {
    monitoring_notification_channels = [
      google_monitoring_notification_channel.budget_email.id
    ]
    disable_default_iam_recipients = false
  }
}

output "budget_id" {
  description = "Budget ID"
  value       = google_billing_budget.monthly_budget.id
}

output "budget_notification_channel_id" {
  description = "Budget notification channel ID"
  value       = google_monitoring_notification_channel.budget_email.id
}
