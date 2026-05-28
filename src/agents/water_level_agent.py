import asyncio
from src.graph.state import FloodMonitoringState
from src.tools.usgs_tool import USGSTool

async def water_level_agent_node(state: FloodMonitoringState) -> dict:
    """Worker Agent: Fetches real-time USGS River levels for all configured gauges in parallel."""
    
    target_sites = state.get("target_gauges", [])
    if not target_sites:
        return {
            "errors": ["No river sites supplied for USGS monitoring."],
            "completed_agents": ["water_level_agent"]
        }
        
    print(f"[Water Level Agent] Gathering current levels for {len(target_sites)} gauges...")
    
    # Run API calls in parallel using asyncio.gather
    tasks = [USGSTool.get_current_reading(site) for site in target_sites]
    results = await asyncio.gather(*tasks)
    
    # Clean out None results
    valid_readings = [r for r in results if r is not None]
    
    print(f"[Water Level Agent] Successfully retrieved {len(valid_readings)}/{len(target_sites)} gauges.")
    
    return {
        "gauge_readings": valid_readings,
        "completed_agents": ["water_level_agent"]
    }
