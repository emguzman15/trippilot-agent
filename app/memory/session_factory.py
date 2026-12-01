# app/memory/session_factory.py
import os
from google.adk.sessions import DatabaseSessionService

def build_session_service() -> DatabaseSessionService:
  """Creates a persistent SQL-backed ADK session service."""
  db_url = os.getenv(
      "TRIPPILOT_DB_URL",
      "sqlite+aiosqlite:///./trippilot_sessions.db",
  )
  return DatabaseSessionService(db_url=db_url)
