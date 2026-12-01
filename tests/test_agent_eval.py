# tests/test_agent_eval.py
import os
import pytest
from google.adk.evaluation.agent_evaluator import AgentEvaluator

@pytest.mark.asyncio
@pytest.mark.skipif(
    os.getenv("RUN_LIVE_EVALS", "false").lower() != "true",
    reason="Set RUN_LIVE_EVALS=true with Vertex/Gemini auth to run.",
)
async def test_trippilot_golden_evalset():
  eval_file = os.path.join(
      os.path.dirname(__file__), "evals", "trippilot.evalset.json"
  )
  await AgentEvaluator.evaluate(
      agent_module="app.agent",
      eval_dataset_file_path_or_dir=eval_file,
      num_runs=1,
  )
