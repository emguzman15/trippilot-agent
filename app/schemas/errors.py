# app/schemas/errors.pyi
from pydantic import BaseModel, Field

class GuidedToolError(BaseModel):
  """Structured error payload guiding the LLM to recover gracefully."""

  status: str = Field(default="error")
  error_code: str = Field(description="Machine-readable error code.")
  message: str = Field(description="Human-readable failure explanation.")
  recovery_instruction: str = Field(
      description="Exact next step the agent should take to recover."
  )
