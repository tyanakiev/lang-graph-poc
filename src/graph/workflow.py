from langgraph.graph import StateGraph, END
from src.graph.state import FloodMonitoringState
from src.graph.checkpointer import get_simple_sqlite_checkpointer

# Import all node functions
from src.agents.supervisor import supervisor_node
from src.agents.water_level_agent import water_level_agent_node
from src.agents.nws_forecast_agent import nws_forecast_agent_node
from src.agents.satellite_agent import satellite_agent_node
from src.agents.risk_assessment_agent import risk_assessment_agent_node
from src.agents.alert_agent import alert_agent_node

def route_next(state: FloodMonitoringState):
    """Conditional router based on supervisor's choice."""
    next_node = state.get("next")
    if next_node == "__end__":
        return END
    return next_node

def create_workflow():
    """Assembles and compiles the StateGraph workflow."""
    builder = StateGraph(FloodMonitoringState)
    
    # 1. Define nodes
    builder.add_node("supervisor", supervisor_node)
    builder.add_node("water_level_agent", water_level_agent_node)
    builder.add_node("nws_forecast_agent", nws_forecast_agent_node)
    builder.add_node("satellite_agent", satellite_agent_node)
    builder.add_node("risk_assessment_agent", risk_assessment_agent_node)
    builder.add_node("alert_agent", alert_agent_node)
    
    # 2. Set flow paths
    builder.set_entry_point("supervisor")
    
    # All worker nodes return to the supervisor to evaluate next steps
    builder.add_edge("water_level_agent", "supervisor")
    builder.add_edge("nws_forecast_agent", "supervisor")
    builder.add_edge("satellite_agent", "supervisor")
    builder.add_edge("risk_assessment_agent", "supervisor")
    builder.add_edge("alert_agent", "supervisor")
    
    # Dynamic routing via conditional edge out of the supervisor
    builder.add_conditional_edges(
        "supervisor",
        route_next,
        {
            "water_level_agent": "water_level_agent",
            "nws_forecast_agent": "nws_forecast_agent",
            "satellite_agent": "satellite_agent",
            "risk_assessment_agent": "risk_assessment_agent",
            "alert_agent": "alert_agent",
            END: END
        }
    )
    
    # Compile with persistence SQLite checkpointer
    checkpointer = get_simple_sqlite_checkpointer()
    return builder.compile(checkpointer=checkpointer)
