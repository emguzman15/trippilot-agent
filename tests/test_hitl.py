# tests/test_hitl.py
from app.tools.booking_tools import (
    _requires_booking_approval,
    cancel_flight_reservation,
    cancel_reservation_tool,
    commit_booking_tool,
    commit_nonrefundable_booking,
)


def test_booking_approval_gate_rules():
  # Non-refundable always requires human confirmation
  assert _requires_booking_approval("TP-104", 120.0, False) is True
  # High-value (>= $250) requires human confirmation even if refundable
  assert _requires_booking_approval("TP-208", 585.0, True) is True
  # Low-value refundable can proceed without confirmation
  assert _requires_booking_approval("TP-999", 150.0, True) is False


def test_hitl_function_tools_enforce_confirmation():
  assert callable(commit_booking_tool._require_confirmation)
  assert cancel_reservation_tool._require_confirmation is True


def test_booking_tool_outputs():
  booked = commit_nonrefundable_booking("TP-104", 420.0, False)
  assert booked["status"] == "confirmed"
  assert booked["confirmation_code"] == "PNR-TP-104-SYN"

  cancelled = cancel_flight_reservation("PNR-TP-104-SYN", "Weather disruption")
  assert cancelled["status"] == "cancelled"
