variable "project_id" {
  type        = string
  description = "Sandbox GCP project ID for TripPilot."
}

variable "region" {
  type        = string
  default     = "us-central1"
  description = "Primary GCP region."
}
