from datetime import datetime
from src.graph.state import FloodMonitoringState
from src.models.schemas import RiskReport, RiverRiskSummary, RiskLevel, FloodAlert

def risk_assessment_agent_node(state: FloodMonitoringState) -> dict:
    """Worker Agent: Aggregates current gauge levels, future forecasts, and spatial NDWI anomalies
    to determine highly robust composite flood risk assessments.
    """
    
    gauge_readings = {r.site_id: r for r in state.get("gauge_readings", [])}
    forecasts = {f.site_id: f for f in state.get("forecasts", [])}
    satellites = {s.site_id: s for s in state.get("satellite_data", [])}
    
    target_sites = state.get("target_gauges", [])
    
    print(f"[Risk Scorer] Initiating aggregate assessment for {len(target_sites)} water corridors...")
    
    summaries = []
    max_severity = RiskLevel.NORMAL
    alerts = []
    
    # Quantitative Risk Level to Numeric Weights mapping for mathematical composites
    risk_weights = {
        RiskLevel.NORMAL: 0.1,
        RiskLevel.WATCH: 0.4,
        RiskLevel.WARNING: 0.8,
        RiskLevel.EMERGENCY: 1.0
    }
    
    for site in target_sites:
        g = gauge_readings.get(site.site_id)
        f = forecasts.get(site.site_id)
        s = satellites.get(site.site_id)
        
        # Get individual statuses (fallback to NORMAL if missing data)
        g_status = g.status if g else RiskLevel.NORMAL
        f_status = f.status if f else RiskLevel.NORMAL
        s_status = s.status if s else RiskLevel.NORMAL
        
        # Numeric scores
        g_val = risk_weights[g_status]
        f_val = risk_weights[f_status]
        s_val = risk_weights[s_status]
        
        # Composite Calculation: 40% current height, 35% weather trends, 25% satellite spatial expansion
        composite_score = (g_val * 0.4) + (f_val * 0.35) + (s_val * 0.25)
        
        # Classify final risk category from composite score
        if composite_score >= 0.85:
            overall = RiskLevel.EMERGENCY
        elif composite_score >= 0.65:
            overall = RiskLevel.WARNING
        elif composite_score >= 0.35:
            overall = RiskLevel.WATCH
        else:
            overall = RiskLevel.NORMAL
            
        # Promote maximum severity
        if risk_weights[overall] > risk_weights[max_severity]:
            max_severity = overall
            
        summaries.append(RiverRiskSummary(
            site_id=site.site_id,
            river=site.river,
            town=site.town,
            current_stage=g.value_ft if g else 0.0,
            flood_stage=site.flood_stage_ft,
            gauge_status=g_status,
            forecast_status=f_status,
            satellite_status=s_status,
            composite_score=round(composite_score, 2),
            overall_status=overall
        ))
        
        # Generate targeted alert messages for anomalous risks
        if overall in [RiskLevel.WARNING, RiskLevel.EMERGENCY]:
            alerts.append(FloodAlert(
                site_id=site.site_id,
                river=site.river,
                town=site.town,
                severity=overall,
                message=f"Critical Alert: The {site.river} near {site.town} shows high combined flood risk "
                        f"(Current stage: {g.value_ft if g else 'N/A'} ft, NWS status: {f_status.value}, "
                        f"Satellite expansion: {s.anomaly_vs_baseline if s else 'N/A'}%).",
                timestamp=datetime.now().isoformat()
            ))
            
    report = RiskReport(
        analysis_date=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        run_id=state.get("run_id", "manual_run"),
        summaries=summaries,
        overall_risk=max_severity
    )
    
    print(f"[Risk Scorer] Assessment completed. Overall system state is: {max_severity.value}")
    
    return {
        "risk_report": report,
        "alerts": alerts,
        "completed_agents": ["risk_assessment_agent"]
    }
