// Dashboard Logic

document.addEventListener('DOMContentLoaded', () => {
    // Only run on dashboard
    if (!document.getElementById('parkingMap')) return;

    let map;
    let markersLayer = L.layerGroup();
    let poiLayer = L.layerGroup();
    let trendChart;
    
    // Initialize Leaflet Map (Dark Theme)
    function initMap() {
        // Centered on Jalandhar, Punjab
        map = L.map('parkingMap').setView([31.3260, 75.5762], 12);
        
        L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
            attribution: '&copy; <a href="https://carto.com/">CARTO</a>',
            subdomains: 'abcd',
            maxZoom: 20
        }).addTo(map);
        
        markersLayer.addTo(map);
        poiLayer.addTo(map);
    }

    // Initialize Chart.js with dark theme styling
    function initChart() {
        const ctx = document.getElementById('trendChart').getContext('2d');
        Chart.defaults.color = '#94a3b8';
        Chart.defaults.font.family = 'Inter';
        
        trendChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: [],
                datasets: []
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'top',
                        labels: {
                            usePointStyle: true,
                            boxWidth: 8
                        }
                    },
                    tooltip: {
                        mode: 'index',
                        intersect: false,
                        backgroundColor: 'rgba(15, 23, 42, 0.9)',
                        titleColor: '#fff',
                        bodyColor: '#cbd5e1',
                        borderColor: 'rgba(255,255,255,0.1)',
                        borderWidth: 1
                    }
                },
                scales: {
                    x: {
                        grid: { color: 'rgba(255, 255, 255, 0.05)' }
                    },
                    y: {
                        grid: { color: 'rgba(255, 255, 255, 0.05)' },
                        min: 0,
                        max: 1,
                        ticks: {
                            callback: function(value) { return (value * 100) + '%'; }
                        }
                    }
                },
                interaction: {
                    mode: 'nearest',
                    axis: 'x',
                    intersect: false
                }
            }
        });
    }

    // Fetch and Update Map and KPIs
    async function updateAvailability() {
        try {
            const res = await fetch('/api/availability');
            const data = await res.json();
            
            let totalCap = 0;
            let totalAvail = 0;
            
            markersLayer.clearLayers();
            
            data.forEach(zone => {
                totalCap += zone.total_capacity;
                totalAvail += zone.available;
                
                // Color logic based on occupancy
                let color = zone.occupancy_rate > 0.85 ? '#ef4444' : 
                            zone.occupancy_rate > 0.60 ? '#eab308' : '#10b981';
                
                // Add circle marker for zone
                L.circleMarker([zone.lat, zone.lon], {
                    radius: Math.max(10, zone.total_capacity / 50),
                    fillColor: color,
                    color: color,
                    weight: 2,
                    opacity: 0.8,
                    fillOpacity: 0.4
                }).addTo(markersLayer)
                .bindPopup(`
                    <div style="background:#1e293b; color:#f8fafc; padding:10px; border-radius:5px">
                        <strong style="color:#0ea5e9">${zone.zone}</strong><br>
                        Available: ${zone.available} / ${zone.total_capacity}<br>
                        Occupancy: ${(zone.occupancy_rate * 100).toFixed(0)}%
                    </div>
                `);
            });
            
            // Update KPIs
            document.getElementById('kpi-total').innerText = totalCap;
            
            const availEl = document.getElementById('kpi-available');
            availEl.innerText = totalAvail;
            
            // Add subtle flash animation to show update
            availEl.style.opacity = '0.5';
            setTimeout(() => availEl.style.opacity = '1', 200);
            
            const sysOcc = totalCap > 0 ? ((1 - (totalAvail / totalCap)) * 100).toFixed(1) : 0;
            document.getElementById('kpi-occupancy').innerText = sysOcc + '%';
            
        } catch (e) {
            console.error("Error updating availability:", e);
        }
    }

    // Fetch Chart Data
    async function updateChart() {
        try {
            const res = await fetch('/api/hourly_trend');
            const data = await res.json();
            
            const colors = ['#0ea5e9', '#10b981', '#f59e0b', '#ec4899', '#8b5cf6'];
            let datasets = [];
            let i = 0;
            
            for (const [zone, values] of Object.entries(data.datasets)) {
                datasets.push({
                    label: zone,
                    data: values,
                    borderColor: colors[i % colors.length],
                    backgroundColor: colors[i % colors.length] + '20',
                    borderWidth: 2,
                    fill: false,
                    tension: 0.4,
                    pointRadius: 0,
                    pointHitRadius: 10
                });
                i++;
            }
            
            trendChart.data.labels = data.labels;
            trendChart.data.datasets = datasets;
            trendChart.update();
            
        } catch (e) {
            console.error("Error updating chart:", e);
        }
    }

    // Handle Recommendations
    document.getElementById('btn-recommend').addEventListener('click', async () => {
        const btn = document.getElementById('btn-recommend');
        const originalText = btn.innerText;
        btn.innerText = "Searching...";
        btn.style.opacity = 0.7;
        
        try {
            const lat = document.getElementById('rec-lat').value;
            const lon = document.getElementById('rec-lon').value;
            
            const res = await fetch('/api/recommend', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({lat, lon})
            });
            
            const recs = await res.json();
            const resultsDiv = document.getElementById('rec-results');
            resultsDiv.innerHTML = '';
            
            if (recs.length === 0) {
                resultsDiv.innerHTML = '<p class="form-desc">No recommendations found.</p>';
            } else {
                recs.forEach((rec, index) => {
                    const isTop = index === 0;
                    resultsDiv.innerHTML += `
                        <div class="rec-item ${isTop ? 'top-rec' : ''}">
                            <div class="rec-info">
                                <h5>${rec.spot_id} - <span style="color:var(--primary);font-weight:400;font-size:0.9rem">${rec.zone}</span></h5>
                                <p>~${rec.distance_km} km away</p>
                            </div>
                            <div class="rec-badge">${rec.predicted_availability} spots left</div>
                        </div>
                    `;
                });
            }
            
        } catch (e) {
            console.error("Recommendation error:", e);
            document.getElementById('rec-results').innerHTML = '<p class="form-desc" style="color:var(--red)">Error fetching recommendations.</p>';
        } finally {
            btn.innerText = originalText;
            btn.style.opacity = 1;
        }
    });

    async function fetchPOIs() {
        try {
            const res = await fetch('/api/pois');
            const data = await res.json();
            
            data.gas_stations.forEach(station => {
                L.circleMarker([station.lat, station.lon], {
                    radius: 6,
                    fillColor: '#f97316', // Orange
                    color: '#fff',
                    weight: 1,
                    opacity: 1,
                    fillOpacity: 0.8
                }).addTo(poiLayer)
                .bindPopup(`<strong style="color:#f97316">⛽ Oil Pump / Gas Station</strong><br>${station.name}`);
            });
            
            data.tourist_places.forEach(place => {
                L.circleMarker([place.lat, place.lon], {
                    radius: 7,
                    fillColor: '#8b5cf6', // Purple
                    color: '#fff',
                    weight: 1,
                    opacity: 1,
                    fillOpacity: 0.8
                }).addTo(poiLayer)
                .bindPopup(`<strong style="color:#8b5cf6">📸 Tourist Place</strong><br>${place.name}`);
            });
        } catch (e) {
            console.error("Error fetching POIs:", e);
        }
    }

    // Run Initialization
    initMap();
    initChart();
    
    // Initial fetches
    updateAvailability();
    updateChart();
    fetchPOIs();
    
    // Poll for live updates every 10 seconds
    setInterval(updateAvailability, 10000);
});
