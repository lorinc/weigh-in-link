terraform {
  backend "gcs" {
    bucket = "weighin-terraform-state-staging"
  }
}

module "weighin_infrastructure" {
  source = "../../"
  
  project_id  = var.project_id
  region      = "europe-west1"
  environment = "staging"
  
  backend_min_instances  = 0
  backend_max_instances  = 50
  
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
