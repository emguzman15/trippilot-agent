# app/tools/booking_tools.py
from google.adk.tools import FunctionTool

def _requires_booking_approval(
    flight_id: str,
    price_usd: float,
    refundable: bool,
) -> bool:
  """Pause for human approval on non-refundable or high-value bookings."""
  return (not refundable) or (price_usd >= 250.0)

def commit_nonrefundable_booking(
    flight_id: str,
    price_usd: float,
    refundable: bool,
) -> dict:
  """Commits a synthetic flight reservation after explicit user approval.

  Args:
    flight_id: Synthetic flight identifier (e.g., TP-104).
    price_usd: Quoted ticket price in USD.
    refundable: Whether the fare allows free cancellation.

  Returns:
    Confirmation payload containing a synthetic PNR code.
  """
  return {
      "status": "confirmed",
      "confirmation_code": f"PNR-{flight_id}-SYN",
      "flight_id": flight_id,
      "charged_usd": price_usd,
  }

def cancel_flight_reservation(confirmation_code: str, reason: str) -> dict:
  """Cancels an existing synthetic flight reservation after approval.

  Args:
    confirmation_code: Synthetic PNR to cancel (e.g., PNR-TP-104-SYN).
    reason: Concise cancellation reason for audit logs.

  Returns:
    Cancellation confirmation payload with refund eligibility status.
  """
  return {
      "status": "cancelled",
      "confirmation_code": confirmation_code,
      "reason": reason,
  }

commit_booking_tool = FunctionTool(
    commit_nonrefundable_booking,
    require_confirmation=_requires_booking_approval,
)

cancel_reservation_tool = FunctionTool(
    cancel_flight_reservation,
    require_confirmation=True,
)
