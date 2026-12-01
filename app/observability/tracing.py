# app/observability/tracing.py
import os
from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    BatchSpanProcessor,
    ConsoleSpanExporter,
)

_configured = False

def configure_tracing() -> None:
  """Initializes OpenTelemetry with Cloud Trace or local console export."""
  global _configured
  if _configured:
    return
  provider = TracerProvider(
      resource=Resource.create({"service.name": "trippilot-agent"})
  )
  if os.getenv("TRIPPILOT_ENABLE_CLOUD_TRACE", "false").lower() == "true":
    from opentelemetry.exporter.cloud_trace import CloudTraceSpanExporter

    exporter = CloudTraceSpanExporter()
  else:
    exporter = ConsoleSpanExporter()
  provider.add_span_processor(BatchSpanProcessor(exporter))
  trace.set_tracer_provider(provider)
  _configured = True

def get_tracer(name: str):
  return trace.get_tracer(name)
