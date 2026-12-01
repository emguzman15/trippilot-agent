# app/memory/traveler_store.py
import os
import aiosqlite

DB_PATH = os.getenv("TRIPPILOT_MEMORY_DB", "./trippilot_memory.db")

async def upsert_traveler_memory(user_id: str, note: str) -> None:
  """Persists scrubbed traveler preference notes in SQLite."""
  async with aiosqlite.connect(DB_PATH) as db:
    await db.execute(
        "CREATE TABLE IF NOT EXISTS traveler_memory "
        "(user_id TEXT PRIMARY KEY, notes TEXT)"
    )
    await db.execute(
        "INSERT INTO traveler_memory (user_id, notes) VALUES (?, ?) "
        "ON CONFLICT(user_id) DO UPDATE SET notes = excluded.notes",
        (user_id, note),
    )
    await db.commit()
