terraform {
  required_version = ">= 1.5.0"
  
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 7.23"
    }
    google-beta = {
      source  = "hashicorp/google-beta"
      version = "~> 5.0"
    }
  }
  
  backend "gcs" {
    # Bucket name will be provided via backend config
    prefix = "terraform/state"
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

provider "google-beta" {
  project = var.project_id
  region  = var.region
}

# Service Accounts
resource "google_service_account" "backend" {
  account_id   = "weighin-backend-${var.environment}"
  display_name = "Weigh-In Backend Service Account (${var.environment})"
  description  = "Service account for backend Cloud Run service"
}

resource "google_service_account" "frontend" {
  account_id   = "weighin-frontend-${var.environment}"
  display_name = "Weigh-In Frontend Service Account (${var.environment})"
  description  = "Service account for frontend Cloud Run service"
}

# Grant backend service account access to Cloud SQL
resource "google_project_iam_member" "backend_sql_client" {
  project = var.project_id
  role    = "roles/cloudsql.client"
  member  = "serviceAccount:${google_service_account.backend.email}"
}

# Grant backend service account access to Secret Manager
resource "google_project_iam_member" "backend_secret_accessor" {
  project = var.project_id
  role    = "roles/secretmanager.secretAccessor"
  member  = "serviceAccount:${google_service_account.backend.email}"
}

# Grant backend service account access to Firestore
resource "google_project_iam_member" "backend_firestore_user" {
  project = var.project_id
  role    = "roles/datastore.user"
  member  = "serviceAccount:${google_service_account.backend.email}"
}

# Grant backend service account access to Cloud Storage
resource "google_project_iam_member" "backend_storage_admin" {
  project = var.project_id
  role    = "roles/storage.objectAdmin"
  member  = "serviceAccount:${google_service_account.backend.email}"
}

# Grant backend service account access to Vertex AI
resource "google_project_iam_member" "backend_vertex_user" {
  project = var.project_id
  role    = "roles/aiplatform.user"
  member  = "serviceAccount:${google_service_account.backend.email}"
}

# Cloud Storage bucket for static assets
resource "google_storage_bucket" "static_assets" {
  name          = "${var.project_id}-static-assets-${var.environment}"
  location      = var.region
  force_destroy = false
  
  uniform_bucket_level_access = true
  
  versioning {
    enabled = true
  }
  
  lifecycle_rule {
    condition {
      num_newer_versions = 3
    }
    action {
      type = "Delete"
    }
  }
  
  cors {
    origin          = ["*"]
    method          = ["GET", "HEAD"]
    response_header = ["*"]
    max_age_seconds = 3600
  }
}

# Make bucket publicly readable
resource "google_storage_bucket_iam_member" "static_assets_public" {
  bucket = google_storage_bucket.static_assets.name
  role   = "roles/storage.objectViewer"
  member = "allUsers"
}

# Networking Module
module "networking" {
  source = "./modules/networking"
  
  project_id         = var.project_id
  region             = var.region
  environment        = var.environment
  enable_cdn         = var.enable_cdn
  enable_cloud_armor = var.enable_cloud_armor
}

# Cloud SQL Module
module "cloud_sql" {
  source = "./modules/cloud-sql"
  
  project_id                     = var.project_id
  region                         = var.region
  environment                    = var.environment
  db_tier                        = var.db_tier
  db_availability_type           = var.db_availability_type
  network_id                     = module.networking.network_id
  backup_retention_days          = var.backup_retention_days
  enable_point_in_time_recovery  = var.enable_point_in_time_recovery
  dr_region                      = var.dr_region
}

# Cloud Run Backend Module
module "cloud_run_backend" {
  source = "./modules/cloud-run"
  
  project_id         = var.project_id
  region             = var.region
  environment        = var.environment
  service_name       = "weighin-backend"
  service_account    = google_service_account.backend.email
  min_instances      = var.backend_min_instances
  max_instances      = var.backend_max_instances
  cpu                = var.backend_cpu
  memory             = var.backend_memory
  
  env_vars = {
    NODE_ENV    = var.environment == "production" ? "production" : "staging"
    DB_HOST     = module.cloud_sql.private_ip_address
    DB_NAME     = "weighin"
    DB_USER     = "weighin-app"
    ENVIRONMENT = var.environment
  }
  
  secrets = {
    DB_PASSWORD = {
      secret_name = module.cloud_sql.db_password_secret_id
      version     = "latest"
    }
  }
  
  depends_on = [module.cloud_sql]
}

# Cloud Run Frontend Module
module "cloud_run_frontend" {
  source = "./modules/cloud-run"
  
  project_id         = var.project_id
  region             = var.region
  environment        = var.environment
  service_name       = "weighin-frontend"
  service_account    = google_service_account.frontend.email
  min_instances      = var.frontend_min_instances
  max_instances      = var.frontend_max_instances
  cpu                = var.frontend_cpu
  memory             = var.frontend_memory
  
  env_vars = {
    NODE_ENV           = var.environment == "production" ? "production" : "staging"
    NEXT_PUBLIC_API_URL = module.cloud_run_backend.service_url
    ENVIRONMENT        = var.environment
  }
  
  secrets = {}
  
  depends_on = [module.cloud_run_backend]
}

# Monitoring Module
module "monitoring" {
  source = "./modules/monitoring"
  
  project_id              = var.project_id
  region                  = var.region
  environment             = var.environment
  alert_email             = var.alert_email
  backend_service_name    = module.cloud_run_backend.service_name
  frontend_service_name   = module.cloud_run_frontend.service_name
  db_instance_name        = module.cloud_sql.instance_name
}

# CDN Backend Bucket (if CDN enabled)
resource "google_compute_backend_bucket" "cdn_backend" {
  count       = var.enable_cdn ? 1 : 0
  name        = "weighin-cdn-backend-${var.environment}"
  bucket_name = google_storage_bucket.static_assets.name
  enable_cdn  = true
  
  cdn_policy {
    cache_mode        = "CACHE_ALL_STATIC"
    client_ttl        = 3600
    default_ttl       = 3600
    max_ttl           = 86400
    negative_caching  = true
    serve_while_stale = 86400
  }
}
