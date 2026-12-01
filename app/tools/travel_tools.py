# app/tools/travel_tools.py
from pydantic import ValidationError
from app.schemas.errors import GuidedToolError
from app.schemas.travel import (
    FlightOption,
    FlightSearchRequest,
    FlightSearchResponse,
)

SYNTHETIC_FLIGHTS = [
    FlightOption(
        flight_id="TP-104",
        carrier="SkyMock Air",
        origin_iata="SFO",
        destination_iata="JFK",
        price_usd=420.0,
        refundable=False,
        on_time_probability=0.92,
    ),
    FlightOption(
        flight_id="TP-208",
        carrier="CloudLine",
        origin_iata="SFO",
        destination_iata="JFK",
        price_usd=585.0,
        refundable=True,
        on_time_probability=0.96,
    ),
]

def search_synthetic_flights(
    origin_iata: str,
    destination_iata: str,
    departure_date: str,
    max_budget_usd: float,
) -> dict:
  """Searches synthetic available flights matching route and budget.

  Args:
    origin_iata: 3-letter uppercase IATA departure code (e.g., SFO).
    destination_iata: 3-letter uppercase IATA arrival code (e.g., JFK).
    departure_date: ISO calendar date in YYYY-MM-DD format.
    max_budget_usd: Positive upper budget limit in US dollars.

  Returns:
    A FlightSearchResponse dict on success, or a GuidedToolError dict
    with recovery_instruction when validation fails or no fares match.
  """
  try:
    req = FlightSearchRequest(
        origin_iata=origin_iata.upper(),
        destination_iata=destination_iata.upper(),
        departure_date=departure_date,
        max_budget_usd=max_budget_usd,
    )
  except ValidationError as exc:
    return GuidedToolError(
        error_code="INVALID_FLIGHT_QUERY",
        message=f"Invalid flight search inputs: {exc.errors()[0]['msg']}",
        recovery_instruction=(
            "Convert city names to 3-letter IATA codes, use YYYY-MM-DD "
            "dates, and verify max_budget_usd is greater than 0 before "
            "retrying search_synthetic_flights."
        ),
    ).model_dump()

  matches = [
      f for f in SYNTHETIC_FLIGHTS
      if f.origin_iata == req.origin_iata
      and f.destination_iata == req.destination_iata
      and f.price_usd <= req.max_budget_usd
  ]
  if not matches:
    return GuidedToolError(
        error_code="NO_FLIGHTS_IN_BUDGET",
        message=(
            f"No synthetic flights found from {req.origin_iata} to "
            f"{req.destination_iata} under ${req.max_budget_usd:.2f}."
        ),
        recovery_instruction=(
            "Inform the traveler that no fares fit the current cap, "
            "suggest raising the budget by 20% or checking nearby dates, "
            "and ask how they want to proceed."
        ),
    ).model_dump()

  return FlightSearchResponse(options=matches).model_dump()
