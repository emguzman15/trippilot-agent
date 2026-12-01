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
