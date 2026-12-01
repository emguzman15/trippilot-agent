# tests/test_tools.py
from app.tools.travel_tools import (
    fetch_destination_weather_alert,
    lookup_traveler_loyalty_profile,
    search_synthetic_flights,
    search_synthetic_hotels,
)


def test_search_synthetic_flights_success():
  res = search_synthetic_flights("sfo", "jfk", "2026-12-10", 600.0)
  assert res["status"] == "ok"
  assert len(res["options"]) == 2


def test_search_synthetic_flights_guided_error_on_invalid_iata():
  res = search_synthetic_flights("San Francisco", "JFK", "2026-12-10", 600.0)
  assert res["status"] == "error"
  assert res["error_code"] == "INVALID_FLIGHT_QUERY"
  assert "IATA" in res["recovery_instruction"]


def test_search_synthetic_flights_guided_error_on_low_budget():
  res = search_synthetic_flights("SFO", "JFK", "2026-12-10", 50.0)
  assert res["status"] == "error"
  assert res["error_code"] == "NO_FLIGHTS_IN_BUDGET"
  assert res["recovery_instruction"]


def test_search_synthetic_hotels_and_weather():
  hotels = search_synthetic_hotels("JFK", "2026-12-10", 250.0)
  assert hotels["status"] == "ok"
  assert len(hotels["options"]) == 1

  weather = fetch_destination_weather_alert("JFK", "2026-12-10")
  assert weather["status"] == "ok"
  assert weather["severity"] == "MODERATE"


def test_lookup_traveler_loyalty_profile_found_and_missing():
  found = lookup_traveler_loyalty_profile("TRV-001")
  assert found["status"] == "ok"
  assert found["loyalty_tier"] == "Synthetic Gold"

  missing = lookup_traveler_loyalty_profile("TRV-999")
  assert missing["status"] == "error"
  assert missing["error_code"] == "TRAVELER_PROFILE_NOT_FOUND"
