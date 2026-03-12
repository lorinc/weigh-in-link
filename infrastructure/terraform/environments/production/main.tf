terraform {
  backend "gcs" {
    bucket = "weighin-terraform-state-production"
  }
}

module "weighin_infrastructure" {
  source = "../../"
  
  project_id  = var.project_id
  region      = "us-central1"
  environment = "production"
  
  db_tier              = "db-custom-2-7680"
  db_availability_type = "REGIONAL"
  
  backend_min_instances  = 2
  backend_max_instances  = 200
  frontend_min_instances = 1
  frontend_max_instances = 100
  
  backend_cpu    = "2"
  backend_memory = "512Mi"
  
  frontend_cpu    = "1"
  frontend_memory = "256Mi"
  
  enable_cdn          = true
  enable_cloud_armor  = true
  
  alert_email = var.alert_email
  
  backup_retention_days         = 30
  enable_point_in_time_recovery = true
  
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
