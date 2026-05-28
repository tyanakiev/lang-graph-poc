from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field

class RiskLevel(str, Enum):
    NORMAL = "NORMAL"
    WATCH = "WATCH"
    WARNING = "WARNING"
    EMERGENCY = "EMERGENCY"

class GaugeSite(BaseModel):
    site_id: str = Field(..., description="USGS Site Identification Number")
    name: str = Field(..., description="Display name of the site/river segment")
    town: str = Field(..., description="Nearest major town or community")
    river: str = Field(..., description="Name of the river")
    latitude: float
    longitude: float
    flood_stage_ft: float = Field(..., description="Action/Minor Flood level in feet")
    moderate_flood_stage_ft: Optional[float] = None
    major_flood_stage_ft: Optional[float] = None

class GaugeReading(BaseModel):
    site_id: str
    name: str
    town: str
    river: str
    timestamp: str
    value_ft: float = Field(..., description="Current water level in feet")
    discharge_cfs: Optional[float] = Field(None, description="Current streamflow in cubic feet per second")
    percent_of_flood_stage: float
    status: RiskLevel

class ForecastData(BaseModel):
    site_id: str
    town: str
    river: str
    timestamp: str
    forecast_steps: List[dict] = Field(default=[], description="List of dicts representing forecast timestamp and expected stage")
    peak_stage_ft: float
    peak_timestamp: str
    active_alerts: List[str] = Field(default=[])
    status: RiskLevel

class SatelliteAnalysis(BaseModel):
    site_id: str
    town: str
    river: str
    timestamp: str
    ndwi_score: float = Field(..., description="0.0 - 1.0 water index score")
    flood_extent_km2: float
    anomaly_vs_baseline: float = Field(..., description="Percentage deviation from typical baseline water extent")
    image_url: Optional[str] = None
    status: RiskLevel

class RiverRiskSummary(BaseModel):
    site_id: str
    river: str
    town: str
    current_stage: float
    flood_stage: float
    gauge_status: RiskLevel
    forecast_status: RiskLevel
    satellite_status: RiskLevel
    composite_score: float = Field(..., description="Aggregated risk score from 0.0 to 1.0")
    overall_status: RiskLevel

class RiskReport(BaseModel):
    analysis_date: str
    run_id: str
    summaries: List[RiverRiskSummary] = []
    overall_risk: RiskLevel = RiskLevel.NORMAL

class FloodAlert(BaseModel):
    site_id: str
    river: str
    town: str
    severity: RiskLevel
    message: str
    timestamp: str

# 8 Gauges covering major Wisconsin rivers near population centers
DEFAULT_GAUGES = [
    GaugeSite(
        site_id="05400760",
        name="Wisconsin River at Wausau",
        town="Wausau",
        river="Wisconsin River",
        latitude=44.9602,
        longitude=-89.6285,
        flood_stage_ft=10.0,
        moderate_flood_stage_ft=11.5,
        major_flood_stage_ft=13.0
    ),
    GaugeSite(
        site_id="05404000",
        name="Wisconsin River near Wisconsin Dells",
        town="Wisconsin Dells",
        river="Wisconsin River",
        latitude=43.6219,
        longitude=-89.7915,
        flood_stage_ft=15.0,
        moderate_flood_stage_ft=18.0,
        major_flood_stage_ft=20.0
    ),
    GaugeSite(
        site_id="05406000",
        name="Wisconsin River at Portage",
        town="Portage",
        river="Wisconsin River",
        latitude=43.5350,
        longitude=-89.4673,
        flood_stage_ft=17.0,
        moderate_flood_stage_ft=18.5,
        major_flood_stage_ft=20.0
    ),
    GaugeSite(
        site_id="04082500",
        name="Fox River at Oshkosh",
        town="Oshkosh",
        river="Fox River",
        latitude=44.0158,
        longitude=-88.5415,
        flood_stage_ft=3.5,
        moderate_flood_stage_ft=4.0,
        major_flood_stage_ft=4.5
    ),
    GaugeSite(
        site_id="04085000",
        name="Fox River at Green Bay",
        town="Green Bay",
        river="Fox River",
        latitude=44.5264,
        longitude=-88.0084,
        flood_stage_ft=4.0,
        moderate_flood_stage_ft=5.0,
        major_flood_stage_ft=6.0
    ),
    GaugeSite(
        site_id="05369500",
        name="Chippewa River at Eau Claire",
        town="Eau Claire",
        river="Chippewa River",
        latitude=44.8027,
        longitude=-91.5038,
        flood_stage_ft=752.0,  # Elevation-based or custom local datum
        moderate_flood_stage_ft=754.0,
        major_flood_stage_ft=756.0
    ),
    GaugeSite(
        site_id="05436500",
        name="Rock River at Janesville",
        town="Janesville",
        river="Rock River",
        latitude=42.6828,
        longitude=-89.0298,
        flood_stage_ft=8.0,
        moderate_flood_stage_ft=9.5,
        major_flood_stage_ft=10.5
    ),
    GaugeSite(
        site_id="04087000",
        name="Milwaukee River at Milwaukee",
        town="Milwaukee",
        river="Milwaukee River",
        latitude=43.0803,
        longitude=-87.9137,
        flood_stage_ft=7.0,
        moderate_flood_stage_ft=9.0,
        major_flood_stage_ft=11.0
    )
]
