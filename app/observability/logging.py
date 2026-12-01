# app/observability/logging.py
import structlog
from opentelemetry import trace

def _inject_trace_context(_, __, event_dict: dict) -> dict:
  span = trace.get_current_span()
  ctx = span.get_span_context()
  if ctx and ctx.is_valid:
    event_dict["trace_id"] = format(ctx.trace_id, "032x")
    event_dict["span_id"] = format(ctx.span_id, "016x")
  return event_dict

structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        _inject_trace_context,
        structlog.processors.JSONRenderer(),
    ]
)

def get_logger(name: str):
  return structlog.get_logger(name)
