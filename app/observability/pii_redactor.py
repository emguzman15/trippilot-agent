# app/observability/pii_redactor.py
import os
import re
from typing import Any

PII_PATTERNS = {
    "EMAIL": re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),
    "PHONE": re.compile(r"\b(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b"),
    "PASSPORT": re.compile(r"\b[A-Z]{1,2}\d{7,8}\b"),
    "CARD": re.compile(r"\b(?:\d[ -]*?){13,16}\b"),
}

def contains_raw_pii(text: str) -> bool:
  """Returns True if any synthetic PII pattern is present."""
  return any(p.search(text) for p in PII_PATTERNS.values())

def _regex_redact(text: str) -> str:
  redacted = text
  for label, pattern in PII_PATTERNS.items():
    redacted = pattern.sub(f"[REDACTED_{label}]", redacted)
  return redacted

def redact_pii_text(text: str) -> str:
  """Redacts PII via Google Cloud DLP when enabled, else regex fallback."""
  if not text:
    return text
  use_dlp = os.getenv("TRIPPILOT_ENABLE_CLOUD_DLP", "false").lower() == "true"
  project_id = os.getenv("GOOGLE_CLOUD_PROJECT")
  if use_dlp and project_id:
    from google.cloud import dlp_v2

    dlp = dlp_v2.DlpServiceClient()
    response = dlp.deidentify_content(
        request={
            "parent": f"projects/{project_id}/locations/global",
            "deidentify_config": {
                "info_type_transformations": {
                    "transformations": [{
                        "primitive_transformation": {
                            "replace_with_info_type_config": {}
                        }
                    }]
                }
            },
            "inspect_config": {
                "info_types": [
                    {"name": "EMAIL_ADDRESS"},
                    {"name": "PHONE_NUMBER"},
                    {"name": "PASSPORT"},
                    {"name": "CREDIT_CARD_NUMBER"},
                ]
            },
            "item": {"value": text},
        }
    )
    return response.item.value
  return _regex_redact(text)

def redact_payload(payload: Any) -> Any:
  """Recursively scrubs strings in dicts and lists before logging."""
  if isinstance(payload, str):
    return redact_pii_text(payload)
  if isinstance(payload, dict):
    return {k: redact_payload(v) for k, v in payload.items()}
  if isinstance(payload, list):
    return [redact_payload(v) for v in payload]
  return payload
