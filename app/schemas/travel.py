# app/schemas/travel.py
from pydantic import BaseModel, Field


class FlightSearchRequest(BaseModel):
  """Validated parameters for searching synthetic flights."""

  origin_iata: str = Field(
      pattern=r"^[A-Z]{3}$",
      description="3-letter uppercase origin IATA airport code.",
  )
  destination_iata: str = Field(
      pattern=r"^[A-Z]{3}$",
      description="3-letter uppercase destination IATA airport code.",
  )
  departure_date: str = Field(
      pattern=r"^\d{4}-\d{2}-\d{2}$",
      description="Departure date in YYYY-MM-DD format.",
  )
  max_budget_usd: float = Field(
      gt=0, le=20000, description="Maximum ticket price in USD."
  )


class FlightOption(BaseModel):
  """A single synthetic flight option."""

  flight_id: str
  carrier: str
  origin_iata: str
  destination_iata: str
  price_usd: float
  refundable: bool
  on_time_probability: float


class FlightSearchResponse(BaseModel):
  """Structured response returned by search_synthetic_flights."""

  status: str = Field(default="ok")
  options: list[FlightOption] = Field(default_factory=list)


class HotelSearchRequest(BaseModel):
  """Validated parameters for searching synthetic hotels."""

  city_iata: str = Field(
      pattern=r"^[A-Z]{3}$",
      description="3-letter uppercase destination city/airport IATA code.",
  )
  check_in_date: str = Field(
      pattern=r"^\d{4}-\d{2}-\d{2}$",
      description="Check-in date in YYYY-MM-DD format.",
  )
  max_nightly_usd: float = Field(
      gt=0, le=5000, description="Maximum nightly room rate in USD."
  )


class HotelOption(BaseModel):
  """A single synthetic hotel option."""

  hotel_id: str
  name: str
  city_iata: str
  nightly_usd: float
  free_cancellation: bool
  airport_shuttle: bool


class HotelSearchResponse(BaseModel):
  """Structured response returned by search_synthetic_hotels."""

  status: str = Field(default="ok")
  options: list[HotelOption] = Field(default_factory=list)


class WeatherAlertRequest(BaseModel):
  """Validated parameters for fetching synthetic airport weather alerts."""

  airport_iata: str = Field(
      pattern=r"^[A-Z]{3}$",
      description="3-letter uppercase airport IATA code.",
  )
  travel_date: str = Field(
      pattern=r"^\d{4}-\d{2}-\d{2}$",
      description="Travel date in YYYY-MM-DD format.",
  )


class WeatherAlertResponse(BaseModel):
  """Structured weather disruption advisory for an airport."""

  status: str = Field(default="ok")
  airport_iata: str
  travel_date: str
  severity: str
  advisory: str
  expected_delay_minutes: int


class TravelerProfileRequest(BaseModel):
  """Validated parameters for looking up a synthetic traveler profile."""

  traveler_id: str = Field(
      min_length=3,
      max_length=64,
      description="Synthetic traveler identifier (e.g., TRV-001).",
  )


class TravelerProfileResponse(BaseModel):
  """Structured synthetic traveler loyalty and preference profile."""

  status: str = Field(default="ok")
  traveler_id: str
  loyalty_tier: str
  seat_preference: str
  prefers_refundable: bool
  dietary_note: str
  saved_memory_notes: str = ""
