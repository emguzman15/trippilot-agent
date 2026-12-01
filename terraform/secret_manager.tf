resource "google_service_account" "trippilot_runner" {
  account_id   = "trippilot-agent-sa"
  display_name = "TripPilot Agent Runtime SA"
  project      = var.project_id
}

resource "google_secret_manager_secret" "travel_api_key" {
  secret_id = "trippilot-synthetic-api-key"
  project   = var.project_id
  replication {
    auto {}
  }
}

resource "google_secret_manager_secret_iam_member" "runner_access" {
  project   = var.project_id
  secret_id = google_secret_manager_secret.travel_api_key.secret_id
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.trippilot_runner.email}"
}
