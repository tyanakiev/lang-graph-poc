document.addEventListener("DOMContentLoaded", () => {
    // Navigation Panel Controller
    const navItems = document.querySelectorAll(".nav-item");
    const panels = document.querySelectorAll(".tab-panel");
    
    navItems.forEach(item => {
        item.addEventListener("click", () => {
            const targetTab = item.getAttribute("data-tab");
            
            navItems.forEach(n => n.classList.remove("active"));
            panels.forEach(p => p.classList.remove("active"));
            
            item.classList.add("active");
            document.getElementById(`tab-${targetTab}`).classList.add("active");
            
            if (targetTab === "history") {
                fetchHistory();
            } else if (targetTab === "map") {
                fetchGaugesForMap();
            }
        });
    });

    // API endpoints interaction
    const btnRunMonitor = document.getElementById("btn-run-monitor");
    const progressContainer = document.getElementById("progress-container");
    const progressBar = document.getElementById("progress-bar");
    const progressText = document.getElementById("progress-text");
    const progressPercent = document.getElementById("progress-percent");

    btnRunMonitor.addEventListener("click", async () => {
        btnRunMonitor.disabled = true;
        btnRunMonitor.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Initializing...`;
        progressContainer.style.display = "block";
        
        try {
            const response = await fetch("/api/monitor", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ rivers: null }) // Runs all channels
            });
            
            if (!response.ok) throw new Error("Failed to start monitor workflow.");
            
            const data = await response.json();
            pollStatus(data.run_id);
            
        } catch (e) {
            alert(`Error triggering monitor: ${e.message}`);
            resetButton();
        }
    });

    function resetButton() {
        btnRunMonitor.disabled = false;
        btnRunMonitor.innerHTML = `<i class="fa-solid fa-play"></i> Run Telemetry Agent`;
    }

    // Status Polling Loop
    function pollStatus(runId) {
        const interval = setInterval(async () => {
            try {
                const response = await fetch(`/api/status/${runId}`);
                if (!response.ok) return;
                
                const data = await response.json();
                
                // Update Progress bars
                progressBar.style.width = `${data.progress}%`;
                progressPercent.textContent = `${data.progress}%`;
                progressText.textContent = data.step;
                
                if (data.status === "COMPLETED") {
                    clearInterval(interval);
                    resetButton();
                    progressBar.style.width = "100%";
                    progressPercent.textContent = "100%";
                    progressText.textContent = "Workflow completed! Parsing results...";
                    setTimeout(() => {
                        progressContainer.style.display = "none";
                        // Load results into Live UI
                        loadLatestReport(runId);
                    }, 1000);
                } else if (data.status === "FAILED") {
                    clearInterval(interval);
                    resetButton();
                    alert(`Workflow execution failed: ${data.step}`);
                }
                
            } catch (e) {
                console.error("Polling error", e);
            }
        }, 1200);
    }

    // Fetches and populates results on Live Dashboard tab
    async function loadLatestReport(runId) {
        try {
            const response = await fetch(`/api/reports/${runId}`);
            if (!response.ok) return;
            
            const report = await response.json();
            
            // Overall Metrics update
            const overallRisk = document.getElementById("system-overall-risk");
            overallRisk.textContent = report.overall_risk;
            overallRisk.parentElement.parentElement.querySelector(".metric-icon").className = 
                `metric-icon val-${report.overall_risk.toLowerCase()}`;
                
            document.getElementById("total-gauges-count").textContent = `${report.summaries.length} Channels`;
            
            // Populate cards
            const grid = document.getElementById("river-cards-grid");
            grid.innerHTML = "";
            
            report.summaries.forEach(s => {
                const card = document.createElement("div");
                card.className = "river-card";
                
                const badgeColorClass = `val-${s.overall_status.toLowerCase()}`;
                
                card.innerHTML = `
                    <div class="river-card-header">
                        <h3>${s.river}</h3>
                        <span class="loc">${s.town}, WI &bull; ID: ${s.site_id}</span>
                    </div>
                    <div class="readings-stack">
                        <span class="val-label">Stage Height</span>
                        <span class="val-reading">${s.current_stage} ft / ${s.flood_stage} ft</span>
                    </div>
                    <span class="card-status-badge ${badgeColorClass}" style="background-color: ${getHexColor(s.overall_status)};">${s.overall_status}</span>
                `;
                grid.appendChild(card);
            });
            
            // Populate Alerts side log
            const alertsLog = document.getElementById("alerts-log");
            alertsLog.innerHTML = "";
            
            const warningAlerts = report.summaries.filter(s => s.overall_status !== "NORMAL");
            document.getElementById("active-alerts-count").textContent = `${warningAlerts.length} Warnings`;

            if (warningAlerts.length === 0) {
                alertsLog.innerHTML = `
                    <div class="empty-alerts">
                        <i class="fa-solid fa-circle-check empty-icon"></i>
                        <p>All monitored Wisconsin corridors currently normal.</p>
                    </div>
                `;
            } else {
                warningAlerts.forEach(wa => {
                    const alertItem = document.createElement("div");
                    alertItem.className = `alert-item severity-${wa.overall_status.toLowerCase()}`;
                    alertItem.innerHTML = `
                        <div class="alert-item-header">
                            <span class="alert-item-title">${wa.river} - ${wa.town}</span>
                            <span class="alert-item-time">Active</span>
                        </div>
                        <div class="alert-item-body">
                            Combined flood risk threshold breached (Score: ${parseInt(wa.composite_score * 100)}%). 
                            USGS: ${wa.gauge_status}. Weather forecast predicts ${wa.forecast_status}.
                        </div>
                    `;
                    alertsLog.appendChild(alertItem);
                });
            }
            
        } catch (e) {
            console.error("Error loading report", e);
        }
    }

    // Historical Runs Tab
    async function fetchHistory() {
        try {
            const response = await fetch("/api/reports");
            if (!response.ok) return;
            const reports = await response.json();
            
            const rows = document.getElementById("history-rows");
            rows.innerHTML = "";
            
            if (reports.length === 0) {
                rows.innerHTML = `<tr><td colspan="5" style="text-align: center;">No runs archived yet. Run the telemetry agent first.</td></tr>`;
                return;
            }
            
            reports.forEach(r => {
                const tr = document.createElement("tr");
                tr.innerHTML = `
                    <td><strong>${r.run_id}</strong></td>
                    <td>${r.date}</td>
                    <td>${r.summaries_count} Gauges</td>
                    <td><span class="card-status-badge val-${r.overall_risk.toLowerCase()}" style="background-color: ${getHexColor(r.overall_risk)};">${r.overall_risk}</span></td>
                    <td><button class="btn btn-primary" onclick="window.open('/api/reports/${r.run_id}')"><i class="fa-solid fa-file-export"></i> View JSON</button></td>
                `;
                rows.appendChild(tr);
            });
        } catch (e) {
            console.error(e);
        }
    }

    // Map Locations coordinates representation
    async function fetchGaugesForMap() {
        try {
            const response = await fetch("/api/gauges");
            if (!response.ok) return;
            const gauges = await response.json();
            
            const mapList = document.getElementById("map-coordinates-list");
            mapList.innerHTML = "";
            
            gauges.forEach(g => {
                const item = document.createElement("div");
                item.className = "coord-item";
                item.innerHTML = `
                    <h4>${g.name}</h4>
                    <p><strong>Town:</strong> ${g.town}, WI</p>
                    <p><strong>Coordinates:</strong> Lat ${g.latitude.toFixed(4)}, Lon ${g.longitude.toFixed(4)}</p>
                    <p><strong>Action Flood Stage:</strong> ${g.flood_stage_ft} ft</p>
                `;
                mapList.appendChild(item);
            });
        } catch (e) {
            console.error(e);
        }
    }

    function getHexColor(status) {
        const colors = {
            "NORMAL": "#10b981",
            "WATCH": "#eab308",
            "WARNING": "#f97316",
            "EMERGENCY": "#ef4444"
        };
        return colors[status] || "#10b981";
    }
});
