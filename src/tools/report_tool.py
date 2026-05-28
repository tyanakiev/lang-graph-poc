import os
import json
from datetime import datetime
from src.models.schemas import RiskReport, RiskLevel

class ReportTool:
    """Tool to export state structures into beautifully styled, dynamic HTML and JSON report files."""

    @staticmethod
    def generate_html_report(report: RiskReport, output_dir: str) -> str:
        """Compiles a fully-featured standalone monitoring report with modern typography, gauges, and tables."""
        os.makedirs(output_dir, exist_ok=True)
        report_id = report.run_id
        filepath = os.path.join(output_dir, f"report_{report_id}.html")

        # Color codes based on overall risk
        color_map = {
            RiskLevel.NORMAL: "#10b981", # Emerald
            RiskLevel.WATCH: "#f59e0b", # Amber
            RiskLevel.WARNING: "#f97316", # Orange
            RiskLevel.EMERGENCY: "#ef4444" # Red
        }
        bg_gradient_map = {
            RiskLevel.NORMAL: "from-emerald-500/10 to-transparent",
            RiskLevel.WATCH: "from-amber-500/10 to-transparent",
            RiskLevel.WARNING: "from-orange-500/10 to-transparent",
            RiskLevel.EMERGENCY: "from-red-500/10 to-transparent"
        }

        overall_color = color_map.get(report.overall_risk, "#10b981")

        rows = ""
        for s in report.summaries:
            status_badge = f'<span class="badge" style="background-color: {color_map.get(s.overall_status)};">{s.overall_status.value}</span>'
            rows += f"""
            <tr>
                <td><strong>{s.river}</strong></td>
                <td>{s.town}</td>
                <td>{s.current_stage} ft / {s.flood_stage} ft</td>
                <td><span class="badge badge-mini" style="background-color: {color_map.get(s.gauge_status)};">{s.gauge_status.value}</span></td>
                <td><span class="badge badge-mini" style="background-color: {color_map.get(s.forecast_status)};">{s.forecast_status.value}</span></td>
                <td><span class="badge badge-mini" style="background-color: {color_map.get(s.satellite_status)};">{s.satellite_status.value}</span></td>
                <td><strong>{int(s.composite_score * 100)}%</strong></td>
                <td>{status_badge}</td>
            </tr>
            """

        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Wisconsin River Flood Monitoring Report - {report_id}</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');
        :root {{
            --bg-color: #0b0f19;
            --card-bg: #141b2d;
            --text-color: #f3f4f6;
            --border-color: #1f2937;
        }}
        body {{
            font-family: 'Plus Jakarta Sans', sans-serif;
            background-color: var(--bg-color);
            color: var(--text-color);
            margin: 0;
            padding: 40px 20px;
            display: flex;
            justify-content: center;
        }}
        .container {{
            max-width: 1000px;
            width: 100%;
        }}
        .header {{
            background: linear-gradient(135deg, var(--card-bg) 0%, #1e293b 100%);
            border: 1px solid var(--border-color);
            border-radius: 16px;
            padding: 30px;
            margin-bottom: 30px;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        h1 {{
            margin: 0 0 10px 0;
            font-size: 24px;
            font-weight: 700;
        }}
        .meta {{
            color: #9ca3af;
            font-size: 14px;
        }}
        .overall-badge {{
            font-size: 20px;
            font-weight: 700;
            padding: 10px 20px;
            border-radius: 12px;
            color: white;
            text-shadow: 0 2px 4px rgba(0,0,0,0.2);
        }}
        .card {{
            background-color: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 16px;
            padding: 25px;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
            overflow-x: auto;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            text-align: left;
        }}
        th, td {{
            padding: 16px;
            border-bottom: 1px solid var(--border-color);
        }}
        th {{
            color: #9ca3af;
            font-weight: 600;
            font-size: 14px;
            text-transform: uppercase;
        }}
        tr:last-child td {{
            border-bottom: none;
        }}
        .badge {{
            padding: 6px 12px;
            border-radius: 9999px;
            font-size: 12px;
            font-weight: 600;
            color: white;
        }}
        .badge-mini {{
            padding: 4px 8px;
            font-size: 10px;
        }}
        .footer {{
            text-align: center;
            margin-top: 40px;
            color: #6b7280;
            font-size: 12px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div>
                <h1>Wisconsin River Flood Monitor</h1>
                <div class="meta">Report ID: {report_id} &bull; Run Date: {report.analysis_date}</div>
            </div>
            <div class="overall-badge" style="background-color: {overall_color};">
                SYSTEM STATE: {report.overall_risk.value}
            </div>
        </div>

        <div class="card">
            <table>
                <thead>
                    <tr>
                        <th>River</th>
                        <th>Nearest Town</th>
                        <th>Current / Action Stage</th>
                        <th>USGS State</th>
                        <th>NWS Forecast</th>
                        <th>Satellite</th>
                        <th>Risk Score</th>
                        <th>Combined Risk</th>
                    </tr>
                </thead>
                <tbody>
                    {rows}
                </tbody>
            </table>
        </div>

        <div class="footer">
            Generated by Antigravity Production LangGraph POC Framework &bull; All APIs utilized are public and cost-free
        </div>
    </div>
</body>
</html>
"""
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html_content)

        # Also write a JSON equivalent next to it
        json_path = os.path.join(output_dir, f"report_{report_id}.json")
        with open(json_path, "w", encoding="utf-8") as jf:
            json.dump(report.model_dump(), jf, indent=2)

        return filepath
