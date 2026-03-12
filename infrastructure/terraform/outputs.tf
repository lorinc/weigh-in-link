output "backend_url" {
  description = "URL of the backend Cloud Run service"
  value       = module.cloud_run_backend.service_url
}

output "frontend_url" {
  description = "URL of the frontend Cloud Run service"
  value       = module.cloud_run_frontend.service_url
}

output "firestore_database_name" {
  description = "Firestore database name"
  value       = google_firestore_database.database.name
}

output "firestore_location" {
  description = "Firestore database location"
  value       = google_firestore_database.database.location_id
}

output "vpc_network_name" {
  description = "Name of the VPC network"
  value       = module.networking.network_name
}

output "load_balancer_ip" {
  description = "IP address of the load balancer"
  value       = module.networking.load_balancer_ip
}

output "monitoring_dashboard_url" {
  description = "URL to the monitoring dashboard"
  value       = module.monitoring.dashboard_url
}

output "backend_service_account_email" {
  description = "Email of the backend service account"
  value       = google_service_account.backend.email
}

output "frontend_service_account_email" {
  description = "Email of the frontend service account"
  value       = google_service_account.frontend.email
}

output "storage_bucket_name" {
  description = "Name of the Cloud Storage bucket for static assets"
  value       = google_storage_bucket.static_assets.name
}

output "cdn_url" {
  description = "CDN URL for static assets"
  value       = var.enable_cdn ? "https://${google_compute_backend_bucket.cdn_backend[0].name}" : ""
}
