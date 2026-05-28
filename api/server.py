import os
import json
import asyncio
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

from src.models.schemas import DEFAULT_GAUGES, GaugeSite
from src.graph.workflow import create_workflow
from src.config.settings import settings

app = FastAPI(title="Wisconsin River Flood Monitoring Control Center")

# Ensure directories exist
os.makedirs(settings.REPORTS_DIR, exist_ok=True)

# Mount dashboard directory as static files for seamless frontend delivery
# We will create the dashboard directory right after this
dashboard_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard"))
os.makedirs(dashboard_dir, exist_ok=True)
app.mount("/dashboard", StaticFiles(directory=dashboard_dir), name="dashboard")

class RunMonitorRequest(BaseModel):
    rivers: Optional[List[str]] = None  # Filter by specific river names if desired

# Memory cache of active runs to support real-time UI tracking
active_runs = {}

async def run_workflow_async(run_id: str, target_gauges: List[GaugeSite]):
    workflow = create_workflow()
    
    # Initialize state
    initial_state = {
        "run_id": run_id,
        "target_gauges": target_gauges,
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
    
    active_runs[run_id] = {
        "status": "PROCESSING",
        "progress": 10,
        "step": "USGS Gauge readings initialized...",
        "state": initial_state
    }
    
    config = {"configurable": {"thread_id": run_id}}
    
    try:
        # Run workflow step by step to report continuous UI percentage updates
        async for event in workflow.astream(initial_state, config=config):
            # Parse completed agent updates to calculate precise UI loading increments
            for node, values in event.items():
                active_runs[run_id]["step"] = f"Completed agent: {node} node computation."
                completed = values.get("completed_agents", [])
                
                # Update local tracker memory state
                for k, v in values.items():
                    if k in initial_state and v:
                        if isinstance(v, list) and k in ["gauge_readings", "forecasts", "satellite_data", "alerts"]:
                            initial_state[k].extend(v)
                        else:
                            initial_state[k] = v
                
                # Approximate dynamic progress updates
                curr_progress = active_runs[run_id]["progress"]
                active_runs[run_id]["progress"] = min(95, curr_progress + 18)
                
        # Finalize and compile success metrics
        active_runs[run_id]["status"] = "COMPLETED"
        active_runs[run_id]["progress"] = 100
        active_runs[run_id]["step"] = "System Report generated successfully!"
        
    except Exception as e:
        print(f"Graph workflow error for run {run_id}: {str(e)}")
        active_runs[run_id]["status"] = "FAILED"
        active_runs[run_id]["step"] = f"Workflow Error: {str(e)}"

@app.post("/api/monitor")
async def trigger_monitoring(req: RunMonitorRequest, bg_tasks: BackgroundTasks):
    """Triggers an async LangGraph telemetry run and returns a reference run_id."""
    run_id = f"run_{int(datetime.now().timestamp())}"
    
    # Filter gauges
    target_gauges = DEFAULT_GAUGES
    if req.rivers:
        target_gauges = [g for g in DEFAULT_GAUGES if any(r.lower() in g.river.lower() for r in req.rivers)]
        if not target_gauges:
            raise HTTPException(status_code=400, detail="No matching Wisconsin river channels found.")
            
    # Launch background processing task to prevent HTTP timeout blockages
    bg_tasks.add_task(run_workflow_async, run_id, target_gauges)
    
    return {"run_id": run_id, "status": "QUEUED"}

@app.get("/api/status/{run_id}")
async def get_run_status(run_id: str):
    """Retrieves live running progress metrics of the specified thread."""
    if run_id not in active_runs:
        raise HTTPException(status_code=404, detail="Requested monitoring thread not found.")
    return active_runs[run_id]

@app.get("/api/reports")
async def list_reports():
    """Lists metadata for all historical reports archived to disk."""
    files = []
    if os.path.exists(settings.REPORTS_DIR):
        for f in os.listdir(settings.REPORTS_DIR):
            if f.endswith(".json") and f.startswith("report_"):
                try:
                    with open(os.path.join(settings.REPORTS_DIR, f), "r") as jf:
                        data = json.load(jf)
                        files.append({
                            "run_id": data.get("run_id"),
                            "date": data.get("analysis_date"),
                            "overall_risk": data.get("overall_risk"),
                            "summaries_count": len(data.get("summaries", []))
                        })
                except Exception:
                    pass
    # Sort by run ID descending (most recent first)
    files.sort(key=lambda x: x["run_id"] or "", reverse=True)
    return files

@app.get("/api/reports/{run_id}")
async def get_report(run_id: str):
    """Fetches the raw compiled JSON object representing the risk report."""
    filepath = os.path.join(settings.REPORTS_DIR, f"report_{run_id}.json")
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="Full report json not found on disk.")
    with open(filepath, "r") as f:
        return json.load(f)

@app.get("/api/gauges")
async def list_gauges():
    """Returns baseline definitions of monitored regional sites."""
    return DEFAULT_GAUGES

@app.get("/health")
async def health_check():
    return {"status": "healthy", "time": datetime.now().isoformat()}

@app.get("/", response_class=HTMLResponse)
async def serve_index():
    """Fallback index page redirecting users to the premium HTML control console."""
    index_path = os.path.join(dashboard_dir, "index.html")
    if os.path.exists(index_path):
        with open(index_path, "r", encoding="utf-8") as f:
            return f.read()
    return "<h3>Wisconsin River Flood Monitor API Active. Visit <a href='/dashboard/index.html'>/dashboard</a> to access the control panel.</h3>"
