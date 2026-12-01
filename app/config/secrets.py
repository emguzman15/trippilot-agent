# app/config/secrets.py
import os
from functools import lru_cache

@lru_cache(maxsize=16)
def fetch_secret(secret_name: str, default: str | None = None) -> str:
  """Loads a secret from GCP Secret Manager, falling back to env in dev."""
  project_id = os.getenv("GOOGLE_CLOUD_PROJECT")
  use_sm = os.getenv("TRIPPILOT_USE_SECRET_MANAGER", "false").lower() == "true"
  if use_sm and project_id:
    from google.cloud import secretmanager

    client = secretmanager.SecretManagerServiceClient()
    name = f"projects/{project_id}/secrets/{secret_name}/versions/latest"
    response = client.access_secret_version(request={"name": name})
    return response.payload.data.decode("utf-8")

  value = os.getenv(secret_name, default)
  if value is None:
    raise RuntimeError(
        f"Missing required secret '{secret_name}'. Configure Secret "
        "Manager or set the environment variable locally."
    )
  return value
