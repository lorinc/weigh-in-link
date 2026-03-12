terraform {
  backend "gcs" {
    bucket = "weighin-terraform-state-staging"
  }
}

module "weighin_infrastructure" {
  source = "../../"
  
  project_id  = var.project_id
  region      = "us-central1"
  environment = "staging"
  
  db_tier              = "db-custom-1-3840"
  db_availability_type = "ZONAL"
  
  backend_min_instances  = 0
  backend_max_instances  = 50
  frontend_min_instances = 0
  frontend_max_instances = 20
  
  backend_cpu    = "1"
  backend_memory = "512Mi"
  
  frontend_cpu    = "1"
  frontend_memory = "256Mi"
  
  enable_cdn          = false
  enable_cloud_armor  = true
  
  alert_email = var.alert_email
  
  backup_retention_days         = 7
  enable_point_in_time_recovery = false
  
  dr_region = "us-east1"
}

output "backend_url" {
  value = module.weighin_infrastructure.backend_url
}

output "frontend_url" {
  value = module.weighin_infrastructure.frontend_url
}

output "database_connection_name" {
  value     = module.weighin_infrastructure.database_connection_name
  sensitive = true
}
