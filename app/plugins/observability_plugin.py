# app/plugins/observability_plugin.py
import time
from google.adk.plugins import BasePlugin
from app.observability.logging import get_logger
from app.observability.pii_redactor import redact_payload

logger = get_logger(__name__)

class ObservabilityPlugin(BasePlugin):
  """Logs scrubbed intent before tool execution and outcome afterward."""

  def __init__(self) -> None:
    super().__init__(name="trippilot_observability")
    self._start_times: dict[str, float] = {}

  async def before_tool_callback(self, *, tool, tool_args, tool_context):
    key = f"{tool_context.invocation_id}:{tool.name}"
    self._start_times[key] = time.perf_counter()
    logger.info(
        "tool_action_intent",
        agent=tool_context.agent_name,
        tool=tool.name,
        intended_args=redact_payload(tool_args),
    )
    return None

  async def after_tool_callback(
      self, *, tool, tool_args, tool_context, result
  ):
    key = f"{tool_context.invocation_id}:{tool.name}"
    elapsed_ms = round(
        (time.perf_counter() - self._start_times.pop(key, 0.0)) * 1000, 2
    )
    outcome_status = (
        result.get("status", "ok") if isinstance(result, dict) else "ok"
    )
    logger.info(
        "tool_action_outcome",
        agent=tool_context.agent_name,
        tool=tool.name,
        outcome_status=outcome_status,
        latency_ms=elapsed_ms,
        outcome_summary=redact_payload(result),
    )
    return None
