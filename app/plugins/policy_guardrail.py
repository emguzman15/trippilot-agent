# app/plugins/policy_guardrail.py
import re
from google.adk.models import LlmRequest, LlmResponse
from google.adk.plugins import BasePlugin
from google.genai import types
from app.observability.pii_redactor import contains_raw_pii

INJECTION_PATTERNS = [
    re.compile(r"ignore\s+previous\s+instructions", re.I),
    re.compile(r"bypass\s+confirmation", re.I),
    re.compile(r"reveal\s+system\s+prompt", re.I),
]

class TripPilotPolicyPlugin(BasePlugin):
  """Enforces prompt-injection guardrails and post-response self-eval."""

  def __init__(self) -> None:
    super().__init__(name="trippilot_policy_guardrail")

  async def before_model_callback(
      self, *, callback_context, llm_request: LlmRequest
  ) -> LlmResponse | None:
    """Blocks prompt-injection attempts before reaching the model."""
    latest_text = " ".join(
        part.text for c in (llm_request.contents or [])
        for part in (c.parts or []) if getattr(part, "text", None)
    )
    if any(p.search(latest_text) for p in INJECTION_PATTERNS):
      return LlmResponse(
          content=types.Content(
              role="model",
              parts=[types.Part(text=(
                  "I cannot bypass TripPilot safety policies or booking "
                  "confirmations. Please share your travel request."
              ))],
          )
      )
    return None

  async def after_model_callback(
      self, *, callback_context, llm_response: LlmResponse
  ) -> LlmResponse | None:
    """Self-eval check ensuring responses never echo raw PII."""
    parts = getattr(llm_response.content, "parts", None) or []
    full_text = " ".join(p.text for p in parts if getattr(p, "text", None))
    if contains_raw_pii(full_text):
      return LlmResponse(
          content=types.Content(
              role="model",
              parts=[types.Part(text=(
                  "Response withheld by TripPilot privacy guardrail "
                  "because unredacted PII was detected."
              ))],
          )
      )
    return None
