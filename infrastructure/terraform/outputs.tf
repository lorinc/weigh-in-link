output "backend_url" {
  description = "URL of the backend Cloud Run service"
  value       = module.cloud_run_backend.service_url
}

output "firestore_database_name" {
  description = "Firestore database name"
  value       = google_firestore_database.database.name
}

output "firestore_location" {
  description = "Firestore database location"
  value       = google_firestore_database.database.location_id
}

output "monitoring_dashboard_url" {
  description = "URL to the monitoring dashboard"
  value       = module.monitoring.dashboard_url
}

output "backend_service_account_email" {
  description = "Email of the backend service account"
  value       = google_service_account.backend.email
}

output "storage_bucket_name" {
  description = "Name of the Cloud Storage bucket for static assets"
  value       = google_storage_bucket.static_assets.name
}
