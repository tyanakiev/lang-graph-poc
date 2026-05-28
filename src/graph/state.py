import operator
from typing import Annotated, List, Optional, TypedDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
from src.models.schemas import GaugeReading, ForecastData, SatelliteAnalysis, RiskReport, FloodAlert, GaugeSite

def merge_gauge_readings(left: List[GaugeReading], right: List[GaugeReading]) -> List[GaugeReading]:
    # Deduplicate by site_id
    merged = {r.site_id: r for r in left}
    for r in right:
        merged[r.site_id] = r
    return list(merged.values())

def merge_forecasts(left: List[ForecastData], right: List[ForecastData]) -> List[ForecastData]:
    merged = {f.site_id: f for f in left}
    for f in right:
        merged[f.site_id] = f
    return list(merged.values())

def merge_satellite_data(left: List[SatelliteAnalysis], right: List[SatelliteAnalysis]) -> List[SatelliteAnalysis]:
    merged = {s.site_id: s for s in left}
    for s in right:
        merged[s.site_id] = s
    return list(merged.values())

class FloodMonitoringState(TypedDict):
    run_id: str
    target_gauges: List[GaugeSite]
    analysis_date: str

    # Agents update these lists
    gauge_readings: Annotated[List[GaugeReading], merge_gauge_readings]
    forecasts: Annotated[List[ForecastData], merge_forecasts]
    satellite_data: Annotated[List[SatelliteAnalysis], merge_satellite_data]

    # Final scores and outputs
    risk_report: Optional[RiskReport]
    alerts: List[FloodAlert]
    final_report_path: Optional[str]

    # LangGraph structural/routing state
    messages: Annotated[List[BaseMessage], add_messages]
    completed_agents: Annotated[List[str], operator.add]
    errors: List[str]
    next: str
