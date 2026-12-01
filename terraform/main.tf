terraform {
  required_version = ">= 1.5.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 6.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

resource "google_artifact_registry_repository" "trippilot" {
  location      = var.region
  repository_id = "trippilot-images"
  format        = "DOCKER"
}

resource "google_project_iam_member" "trace_agent" {
  project = var.project_id
  role    = "roles/cloudtrace.agent"
  member  = "serviceAccount:${google_service_account.trippilot_runner.email}"
}

resource "google_cloud_run_v2_service" "trippilot" {
  name     = "trippilot-agent"
  location = var.region

  template {
    service_account = google_service_account.trippilot_runner.email
    containers {
      image = "${var.region}-docker.pkg.dev/${var.project_id}/trippilot-images/trippilot:latest"
      env {
        name  = "TRIPPILOT_USE_SECRET_MANAGER"
        value = "true"
      }
      env {
        name = "TRIPPILOT_SYNTHETIC_API_KEY"
        value_source {
          secret_key_ref {
            secret  = google_secret_manager_secret.travel_api_key.secret_id
            version = "latest"
          }
        }
      }
    }
  }
}
