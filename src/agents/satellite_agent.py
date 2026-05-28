import asyncio
from src.graph.state import FloodMonitoringState
from src.tools.satellite_tool import SatelliteTool

async def satellite_agent_node(state: FloodMonitoringState) -> dict:
    """Worker Agent: Extracts MODIS observations and computes local NDWI index updates."""
    
    target_sites = state.get("target_gauges", [])
    analysis_date = state.get("analysis_date", "today")
    
    if not target_sites:
        return {
            "completed_agents": ["satellite_agent"]
        }
        
    print(f"[Satellite Agent] Querying MODIS/Terra imagery bands via NASA GIBS for {len(target_sites)} locations...")
    
    tasks = [SatelliteTool.analyze_gauge_imagery(site, analysis_date) for site in target_sites]
    results = await asyncio.gather(*tasks)
    
    valid_analyses = [s for s in results if s is not None]
    print(f"[Satellite Agent] NDWI indices generated for {len(valid_analyses)} zones.")
    
    return {
        "satellite_data": valid_analyses,
        "completed_agents": ["satellite_agent"]
    }
