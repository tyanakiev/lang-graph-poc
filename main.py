import argparse
import asyncio
import json
from datetime import datetime
from src.graph.workflow import create_workflow
from src.models.schemas import DEFAULT_GAUGES

async def run_cli(rivers_filter=None):
    print("==========================================================")
    print("   WISCONSIN RIVER FLOOD MONITORING — LANGGRAPH WORKFLOW   ")
    print("==========================================================")
    
    target_sites = DEFAULT_GAUGES
    if rivers_filter:
        target_sites = [g for g in DEFAULT_GAUGES if any(rf.lower() in g.river.lower() for rf in rivers_filter)]
        if not target_sites:
            print("Error: No matching Wisconsin river sites found for filters.")
            return

    print(f"Targeting {len(target_sites)} river corridors close to population centers...")
    
    run_id = f"cli_{int(datetime.now().timestamp())}"
    
    initial_state = {
        "run_id": run_id,
        "target_gauges": target_sites,
        "analysis_date": datetime.now().strftime("%Y-%m-%d"),
        "gauge_readings": [],
        "forecasts": [],
        "satellite_data": [],
        "risk_report": None,
        "alerts": [],
        "final_report_path": None,
        "completed_agents": [],
        "errors": [],
        "next": "supervisor"
    }
    
    workflow = create_workflow()
    config = {"configurable": {"thread_id": run_id}}
    
    print("\nStarting orchestrator workflow...")
    
    async for event in workflow.astream(initial_state, config=config):
        for node, values in event.items():
            print(f" >> Completed agent: [{node}]")
            if "next" in values:
                print(f"    Next step designated: {values['next']}")
                
    print("\n==========================================================")
    print("   MONITORING RUN COMPLETED SUCCESSFULLY!                 ")
    print("==========================================================")
    print(f"Run ID: {run_id}")
    print("Dynamic HTML & JSON reports have been generated.")
    print("Launch the FastAPI server to view these on the dashboard: `uvicorn api.server:app`")
    print("==========================================================\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Wisconsin Flood Monitor CLI Runner")
    parser.add_argument("--rivers", nargs="+", help="Filter by specific river keywords (e.g. Wisconsin Fox)")
    args = parser.parse_args()
    
    asyncio.run(run_cli(args.rivers))
