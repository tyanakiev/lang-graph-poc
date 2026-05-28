from src.config.settings import settings
from src.graph.state import FloodMonitoringState
from src.tools.report_tool import ReportTool

def alert_agent_node(state: FloodMonitoringState) -> dict:
    """Worker Agent: Compiles telemetry aggregations and exports dynamic HTML reports to disk."""
    
    report = state.get("risk_report")
    if not report:
        print("[Alert Agent] Error: No compiled risk report found in workflow state.")
        return {
            "completed_agents": ["alert_agent"]
        }
        
    print("[Alert Agent] Rendering unified output dashboard files...")
    
    # Save the report to reports/ dir
    filepath = ReportTool.generate_html_report(report, settings.REPORTS_DIR)
    
    print(f"[Alert Agent] Success: Dynamic HTML dashboard written to: {filepath}")
    
    return {
        "final_report_path": filepath,
        "completed_agents": ["alert_agent"]
    }
