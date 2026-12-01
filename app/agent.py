# app/agent.py
from google.adk.agents import LlmAgent, ParallelAgent, SequentialAgent
from google.adk.apps.app import App, EventsCompactionConfig
from app.memory.async_consolidator import (
    schedule_async_memory_consolidation,
)
from app.observability.tracing import configure_tracing
from app.plugins.observability_plugin import ObservabilityPlugin
from app.plugins.policy_guardrail import TripPilotPolicyPlugin
from app.prompts import COORDINATOR_CONSTITUTION
from app.tools.booking_tools import (
    cancel_reservation_tool,
    commit_booking_tool,
)
from app.tools.travel_tools import (
    fetch_destination_weather_alert,
    lookup_traveler_loyalty_profile,
    search_synthetic_flights,
    search_synthetic_hotels,
)

configure_tracing()

FLASH_MODEL = "gemini-2.5-flash"
PRO_MODEL = "gemini-2.5-pro"

flight_scout = LlmAgent(
    name="flight_scout",
    model=FLASH_MODEL,
    instruction="Fetch matching synthetic flight options using your tool.",
    tools=[search_synthetic_flights],
    output_key="flight_options",
)

hotel_scout = LlmAgent(
    name="hotel_scout",
    model=FLASH_MODEL,
    instruction="Fetch matching synthetic hotel options using your tool.",
    tools=[search_synthetic_hotels],
    output_key="hotel_options",
)

weather_scout = LlmAgent(
    name="weather_scout",
    model=FLASH_MODEL,
    instruction="Check destination weather alerts for disruption risk.",
    tools=[fetch_destination_weather_alert],
    output_key="weather_alerts",
)

travel_research_scouts = ParallelAgent(
    name="travel_research_scouts",
    sub_agents=[flight_scout, hotel_scout, weather_scout],
)

itinerary_architect = LlmAgent(
    name="itinerary_architect",
    model=PRO_MODEL,
    instruction=(
        "Synthesize {flight_options}, {hotel_options}, and "
        "{weather_alerts} into a ranked, disruption-resilient itinerary "
        "explaining cost, reliability, and refundability trade-offs."
    ),
    output_key="recommended_itinerary",
)

planning_pipeline = SequentialAgent(
    name="trip_planning_pipeline",
    sub_agents=[travel_research_scouts, itinerary_architect],
)

booking_executor = LlmAgent(
    name="booking_executor",
    model=FLASH_MODEL,
    instruction=(
        "Execute synthetic bookings or cancellations only when the "
        "traveler selects a specific option. Always honor confirmation "
        "prompts."
    ),
    tools=[commit_booking_tool, cancel_reservation_tool],
)

root_agent = LlmAgent(
    name="trip_pilot_coordinator",
    model=FLASH_MODEL,
    instruction=COORDINATOR_CONSTITUTION,
    tools=[lookup_traveler_loyalty_profile],
    sub_agents=[planning_pipeline, booking_executor],
    after_agent_callback=schedule_async_memory_consolidation,
)

app = App(
    name="trippilot",
    root_agent=root_agent,
    plugins=[TripPilotPolicyPlugin(), ObservabilityPlugin()],
    events_compaction_config=EventsCompactionConfig(
        compaction_interval=4,
        overlap_size=1,
        token_threshold=8000,
        event_retention_size=4,
    ),
)
