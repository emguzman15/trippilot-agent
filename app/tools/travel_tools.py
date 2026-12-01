# app/tools/travel_tools.py
import os
import sqlite3
from pydantic import ValidationError
from app.schemas.errors import GuidedToolError
from app.schemas.travel import (
    FlightOption,
    FlightSearchRequest,
    FlightSearchResponse,
    HotelOption,
    HotelSearchRequest,
    HotelSearchResponse,
    TravelerProfileRequest,
    TravelerProfileResponse,
    WeatherAlertRequest,
    WeatherAlertResponse,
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
    FlightOption(
        flight_id="TP-315",
        carrier="Nimbus Jet",
        origin_iata="LAX",
        destination_iata="ORD",
        price_usd=310.0,
        refundable=True,
        on_time_probability=0.89,
    ),
]

SYNTHETIC_HOTELS = [
    HotelOption(
        hotel_id="HTL-JFK-01",
        name="Terminal Vista Suites",
        city_iata="JFK",
        nightly_usd=215.0,
        free_cancellation=True,
        airport_shuttle=True,
    ),
    HotelOption(
        hotel_id="HTL-JFK-02",
        name="Midtown Express Mock Hotel",
        city_iata="JFK",
        nightly_usd=340.0,
        free_cancellation=False,
        airport_shuttle=False,
    ),
    HotelOption(
        hotel_id="HTL-ORD-01",
        name="Lakefront Transit Inn",
        city_iata="ORD",
        nightly_usd=185.0,
        free_cancellation=True,
        airport_shuttle=True,
    ),
]

SYNTHETIC_WEATHER_ALERTS = {
    "JFK": ("MODERATE", "Coastal crosswinds may cause 25-minute arrival spacing.", 25),
    "ORD": ("HIGH", "Winter lake-effect squalls creating 60-minute gate holds.", 60),
    "SFO": ("LOW", "Light morning marine layer; normal operations expected.", 5),
}

SYNTHETIC_PROFILES = {
    "TRV-001": {
        "loyalty_tier": "Synthetic Gold",
        "seat_preference": "aisle",
        "prefers_refundable": True,
        "dietary_note": "vegetarian",
    },
    "TRV-002": {
        "loyalty_tier": "Synthetic Silver",
        "seat_preference": "window",
        "prefers_refundable": False,
        "dietary_note": "none",
    },
}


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


def search_synthetic_hotels(
    city_iata: str,
    check_in_date: str,
    max_nightly_usd: float,
) -> dict:
  """Searches synthetic hotels near a destination airport within budget.

  Args:
    city_iata: 3-letter uppercase IATA city/airport code (e.g., JFK).
    check_in_date: ISO check-in date in YYYY-MM-DD format.
    max_nightly_usd: Positive upper nightly rate limit in US dollars.

  Returns:
    A HotelSearchResponse dict on success, or a GuidedToolError dict
    with recovery_instruction when validation fails or no rooms match.
  """
  try:
    req = HotelSearchRequest(
        city_iata=city_iata.upper(),
        check_in_date=check_in_date,
        max_nightly_usd=max_nightly_usd,
    )
  except ValidationError as exc:
    return GuidedToolError(
        error_code="INVALID_HOTEL_QUERY",
        message=f"Invalid hotel search inputs: {exc.errors()[0]['msg']}",
        recovery_instruction=(
            "Use a 3-letter uppercase IATA code (e.g., JFK), YYYY-MM-DD "
            "check_in_date, and a positive max_nightly_usd before retrying "
            "search_synthetic_hotels."
        ),
    ).model_dump()

  matches = [
      h for h in SYNTHETIC_HOTELS
      if h.city_iata == req.city_iata
      and h.nightly_usd <= req.max_nightly_usd
  ]
  if not matches:
    return GuidedToolError(
        error_code="NO_HOTELS_IN_BUDGET",
        message=(
            f"No synthetic hotels found near {req.city_iata} under "
            f"${req.max_nightly_usd:.2f}/night."
        ),
        recovery_instruction=(
            "Tell the traveler no rooms matched their nightly budget and "
            "suggest raising the nightly cap or checking nearby hubs."
        ),
    ).model_dump()

  return HotelSearchResponse(options=matches).model_dump()


def fetch_destination_weather_alert(
    airport_iata: str,
    travel_date: str,
) -> dict:
  """Fetches synthetic weather and disruption alerts for an airport.

  Args:
    airport_iata: 3-letter uppercase IATA airport code (e.g., JFK).
    travel_date: ISO travel date in YYYY-MM-DD format.

  Returns:
    A WeatherAlertResponse dict with severity and expected delay, or a
    GuidedToolError dict if the inputs fail schema validation.
  """
  try:
    req = WeatherAlertRequest(
        airport_iata=airport_iata.upper(),
        travel_date=travel_date,
    )
  except ValidationError as exc:
    return GuidedToolError(
        error_code="INVALID_WEATHER_QUERY",
        message=f"Invalid weather alert inputs: {exc.errors()[0]['msg']}",
        recovery_instruction=(
            "Provide a 3-letter uppercase IATA airport code and YYYY-MM-DD "
            "travel_date, then retry fetch_destination_weather_alert."
        ),
    ).model_dump()

  severity, advisory, delay = SYNTHETIC_WEATHER_ALERTS.get(
      req.airport_iata,
      ("LOW", "No active weather advisories reported.", 0),
  )
  return WeatherAlertResponse(
      airport_iata=req.airport_iata,
      travel_date=req.travel_date,
      severity=severity,
      advisory=advisory,
      expected_delay_minutes=delay,
  ).model_dump()


def _read_saved_memory_note(traveler_id: str) -> str:
  """Reads persisted scrubbed memory notes from SQLite if present."""
  db_path = os.getenv("TRIPPILOT_MEMORY_DB", "./trippilot_memory.db")
  if not os.path.exists(db_path):
    return ""
  try:
    with sqlite3.connect(db_path) as conn:
      row = conn.execute(
          "SELECT notes FROM traveler_memory WHERE user_id = ?",
          (traveler_id,),
      ).fetchone()
      return row[0] if row else ""
  except sqlite3.Error:
    return ""


def lookup_traveler_loyalty_profile(traveler_id: str) -> dict:
  """Looks up a synthetic traveler loyalty profile and saved preferences.

  Args:
    traveler_id: Synthetic traveler ID (e.g., TRV-001).

  Returns:
    A TravelerProfileResponse dict combining synthetic loyalty status
    and persisted memory notes, or a GuidedToolError dict if unknown.
  """
  try:
    req = TravelerProfileRequest(traveler_id=traveler_id.strip())
  except ValidationError as exc:
    return GuidedToolError(
        error_code="INVALID_TRAVELER_ID",
        message=f"Invalid traveler_id: {exc.errors()[0]['msg']}",
        recovery_instruction=(
            "Ask the traveler for a valid synthetic traveler ID such as "
            "TRV-001 or TRV-002 before retrying."
        ),
    ).model_dump()

  profile = SYNTHETIC_PROFILES.get(req.traveler_id.upper())
  if not profile:
    return GuidedToolError(
        error_code="TRAVELER_PROFILE_NOT_FOUND",
        message=f"No synthetic loyalty profile found for '{req.traveler_id}'.",
        recovery_instruction=(
            "Inform the traveler their profile was not found, proceed with "
            "standard preferences, or ask them to confirm seat and "
            "refundability preferences."
        ),
    ).model_dump()

  return TravelerProfileResponse(
      traveler_id=req.traveler_id.upper(),
      loyalty_tier=profile["loyalty_tier"],
      seat_preference=profile["seat_preference"],
      prefers_refundable=profile["prefers_refundable"],
      dietary_note=profile["dietary_note"],
      saved_memory_notes=_read_saved_memory_note(req.traveler_id.upper()),
  ).model_dump()
