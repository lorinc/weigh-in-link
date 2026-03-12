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
  
  backend_min_instances  = 1
  backend_max_instances  = 100
  frontend_min_instances = 1
  frontend_max_instances = 50
  
  backend_cpu    = "1"
  backend_memory = "512Mi"
  
  frontend_cpu    = "1"
  frontend_memory = "256Mi"
  
  enable_cdn          = false
  enable_cloud_armor  = false
  
  alert_email = var.alert_email
}

output "backend_url" {
  value = module.weighin_infrastructure.backend_url
}

output "frontend_url" {
  value = module.weighin_infrastructure.frontend_url
}

output "firestore_database_name" {
  value = module.weighin_infrastructure.firestore_database_name
}
