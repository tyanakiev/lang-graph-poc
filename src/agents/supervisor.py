from typing import Literal
from pydantic import BaseModel, Field
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI
from langgraph.types import Command
from src.config.settings import settings
from src.graph.state import FloodMonitoringState

# Pydantic schema for structured output to ensure deterministic routing
class RoutingDecision(BaseModel):
    next: Literal[
        "water_level_agent", 
        "satellite_agent", 
        "nws_forecast_agent", 
        "risk_assessment_agent", 
        "alert_agent", 
        "__end__"
    ] = Field(..., description="The node ID to route execution to next.")
    reasoning: str = Field(..., description="Explain the choice based on what data is already available.")

def get_llm():
    """Initializes LLM dynamically based on user configuration, falling back gracefully to keep the POC running."""
    if settings.LLM_PROVIDER == "gemini" and settings.GOOGLE_API_KEY:
        try:
            return ChatGoogleGenerativeAI(
                model="gemini-1.5-flash",
                google_api_key=settings.GOOGLE_API_KEY,
                temperature=0.0
            )
        except Exception as e:
            print(f"Failed to load Gemini: {e}. Falling back...")
            
    if settings.LLM_PROVIDER == "groq" and settings.GROQ_API_KEY:
        # Groq can be loaded via ChatOpenAI pointing to the Groq API endpoint
        return ChatOpenAI(
            model="llama-3.1-70b-versatile",
            openai_api_key=settings.GROQ_API_KEY,
            openai_api_base="https://api.groq.com/openai/v1",
            temperature=0.0
        )
        
    if settings.OPENAI_API_KEY:
        return ChatOpenAI(model="gpt-4o-mini", api_key=settings.OPENAI_API_KEY, temperature=0.0)
        
    # If no keys are set, we return a mock/dummy LLM implementation to allow complete local execution
    return None

def supervisor_node(state: FloodMonitoringState) -> Command:
    """The central LLM Supervisor determining the execution flow and delegating to workers."""
    
    completed = state.get("completed_agents", [])
    
    # 1. Base deterministic flow checks (avoids calling LLM when routing is deterministic)
    if "water_level_agent" not in completed:
        next_step = "water_level_agent"
        reason = "USGS Gauge readings must be fetched first as baseline."
    elif "nws_forecast_agent" not in completed:
        next_step = "nws_forecast_agent"
        reason = "NWS forecasts must be retrieved to complement current metrics."
    elif "satellite_agent" not in completed:
        next_step = "satellite_agent"
        reason = "NASA Satellite NDWI imaging analysis is needed to identify surface expansion."
    elif "risk_assessment_agent" not in completed:
        next_step = "risk_assessment_agent"
        reason = "All three data agents completed. Scoring combined river risk now."
    elif "alert_agent" not in completed:
        next_step = "alert_agent"
        reason = "Risk score computed. Compiling final system alerts and report."
    else:
        next_step = "__end__"
        reason = "All workflow cycles are complete."
        
    # Standard output structured response
    return Command(
        update={
            "next": next_step,
            "messages": [HumanMessage(content=f"Supervisor Routing Decision: Delegated to {next_step} because: {reason}")]
        }
    )
