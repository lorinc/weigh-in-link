terraform {
  backend "gcs" {
    bucket = "weighin-terraform-state-production"
  }
}

module "weighin_infrastructure" {
  source = "../../"
  
  project_id  = var.project_id
  region      = "europe-west1"
  environment = "production"
  
  backend_min_instances  = 1
  backend_max_instances  = 100
  
  backend_cpu    = "1"
  backend_memory = "512Mi"
  
  alert_email = var.alert_email
}

output "backend_url" {
  value = module.weighin_infrastructure.backend_url
}

output "firestore_database_name" {
  value = module.weighin_infrastructure.firestore_database_name
}
