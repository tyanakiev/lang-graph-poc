# Wisconsin River Flood Monitoring — LangGraph POC

A production-grade, stateful multi-agent system designed to monitor major Wisconsin rivers near population centers for flood risk using 100% free APIs. Built using **LangGraph** for resilient multi-agent orchestration, **FastAPI** for backend API endpoints, and a beautiful dark glassmorphic **web control dashboard**.

---

## 🌟 Key Features

*   **Stateful Orchestration Pattern**: Utilizes the LangGraph **Supervisor-Worker pattern** with conditional routing and parallel worker execution.
*   **100% Free Data Streams**:
    *   **USGS WaterServices API**: Fetches real-time gauge heights and discharge streamflow rates (no API key required).
    *   **National Weather Service (NWS) API**: Retrieves local watches, warnings, and 7-day predicted river crest forecasts.
    *   **NASA GIBS (Global Imagery Browse Services)**: Connects to public NASA MODIS/Terra satellite platforms to resolve bounding-box river width anomalies.
*   **Deterministic Risk Scoring**: Employs a robust mathematical scorer balancing current water levels (40%), NWS warnings (35%), and spatial NDWI satellite expansions (25%) instead of unpredictable LLM scoring.
*   **SQLite Durability Checkpointing**: Stores complete workflow history snapshots locally to support state recovery, tracking, and debugging.
*   **Control Room Dashboard**: Vanilla HTML/CSS/JS frontend served directly by FastAPI showing real-time gauge card components, active alert listings, and dynamic execution progress.

---

## 🗺️ Monitored Wisconsin Gauge Sites

We track 8 key locations positioned near population centers vulnerable to flood events:

| River | Location / Town | USGS Site ID | Bounding Coordinates |
|---|---|---|---|
| **Wisconsin River** | Wausau | 05400760 | Lat 44.9602, Lon -89.6285 |
| **Wisconsin River** | Wisconsin Dells | 05404000 | Lat 43.6219, Lon -89.7915 |
| **Wisconsin River** | Portage | 05406000 | Lat 43.5350, Lon -89.4673 |
| **Fox River** | Oshkosh | 04082500 | Lat 44.0158, Lon -88.5415 |
| **Fox River** | Green Bay | 04085000 | Lat 44.5264, Lon -88.0084 |
| **Chippewa River** | Eau Claire | 05369500 | Lat 44.8027, Lon -91.5038 |
| **Rock River** | Janesville | 05436500 | Lat 42.6828, Lon -89.0298 |
| **Milwaukee River** | Milwaukee | 04087000 | Lat 43.0803, Lon -87.9137 |

---

## 🚀 Setup & Execution

### 1. Prerequisites
Make sure you have Python 3.10+ installed.

### 2. Install Dependencies
Clone this workspace and run:
```powershell
pip install -r requirements.txt
```

### 3. Environment Configuration
Copy the sample environment file to `.env`:
```powershell
copy .env.example .env
```
Inside `.env`, configure your preferred LLM provider. To use the completely free Google AI Studio model:
*   Set `LLM_PROVIDER=gemini`
*   Add your `GOOGLE_API_KEY=AIzaSy...`

### 4. Run via CLI Command Line
You can test the multi-agent graph immediately via the terminal:
```powershell
python main.py
```
To run for a specific river channel filter:
```powershell
python main.py --rivers Wisconsin
```

### 5. Start the Web Dashboard
Launch the FastAPI server:
```powershell
uvicorn api.server:app --reload
```
Now, open your web browser and navigate to:
👉 **[http://127.0.0.1:8000](http://127.0.0.1:8000)**

Click **"Run Telemetry Agent"** inside the dashboard to execute the LangGraph multi-agent loop dynamically!

---

## 🛠️ Project Structure

```
├── api/
│   └── server.py          # FastAPI REST Endpoints & Async Queue
├── dashboard/
│   ├── index.html         # Dark Glassmorphism Control Center
│   ├── style.css          # Premium Styling Sheet
│   └── app.js             # SSE Status Poller & Charting Logic
├── src/
│   ├── agents/            # Worker nodes (USGS, NWS, NASA, Risk Scorer, Alerts)
│   ├── config/            # Pydantic Settings
│   ├── graph/             # State definition, workflow compiler, checkpointers
│   ├── models/            # Pydantic Schemas & GaugeSite datasets
│   └── tools/             # Free public API wrappers
├── checkpoints/           # Persistence SQLite storage DB
├── reports/               # HTML and JSON outputs exported on completion
├── main.py                # Command Line runner wrapper
└── requirements.txt       # Dependency declarations
```
