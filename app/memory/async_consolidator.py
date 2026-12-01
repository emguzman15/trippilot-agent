# app/memory/async_consolidator.py
import asyncio
from google.adk.agents.callback_context import CallbackContext
from app.observability.logging import get_logger
from app.observability.pii_redactor import redact_pii_text
from app.observability.tracing import get_tracer
from app.memory.traveler_store import upsert_traveler_memory

logger = get_logger(__name__)
tracer = get_tracer(__name__)
_background_tasks: set[asyncio.Task] = set()

async def _consolidate_worker(user_id: str, session_id: str, summary: str):
  """Background coroutine that scrubs PII and saves long-term memory."""
  with tracer.start_as_current_span("async_memory_consolidation") as span:
    span.set_attribute("trippilot.session_id", session_id)
    scrubbed = redact_pii_text(summary)
    await upsert_traveler_memory(user_id=user_id, note=scrubbed)
    logger.info(
        "memory_consolidated",
        session_id=session_id,
        user_id=user_id,
    )

def schedule_async_memory_consolidation(
    callback_context: CallbackContext,
) -> None:
  """ADK after_agent_callback scheduling non-blocking memory writes."""
  session = callback_context._invocation_context.session
  summary = str(callback_context.state.get("latest_preferences", ""))
  if not summary:
    return
  task = asyncio.create_task(
      _consolidate_worker(
          user_id=session.user_id,
          session_id=session.id,
          summary=summary,
      )
  )
  _background_tasks.add(task)
  task.add_done_callback(_background_tasks.discard)
