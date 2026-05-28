import asyncio
from src.graph.state import FloodMonitoringState
from src.tools.nws_tool import NWSTool

async def nws_forecast_agent_node(state: FloodMonitoringState) -> dict:
    """Worker Agent: Queries active warnings and 7-day predicted gauge crests from NWS."""
    
    target_sites = state.get("target_gauges", [])
    if not target_sites:
        return {
            "completed_agents": ["nws_forecast_agent"]
        }
        
    print(f"[NWS Agent] Requesting forecast vectors for {len(target_sites)} gauges...")
    
    tasks = [NWSTool.get_river_forecast(site) for site in target_sites]
    results = await asyncio.gather(*tasks)
    
    valid_forecasts = [f for f in results if f is not None]
    print(f"[NWS Agent] Forecast data resolved for {len(valid_forecasts)} channels.")
    
    return {
        "forecasts": valid_forecasts,
        "completed_agents": ["nws_forecast_agent"]
    }
