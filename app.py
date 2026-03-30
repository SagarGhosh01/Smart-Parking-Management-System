from flask import Flask, render_template, request, jsonify
import pandas as pd
import numpy as np
import os
import sys

# Add src to path so we can import recommendation
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
from recommendation import get_recommendations

app = Flask(__name__)

# Basic data loader for simulated real-time API
def get_latest_data():
    try:
        df = pd.read_csv("data/parking_data.csv")
        # Get latest records for each spot
        latest = df.sort_values(by='timestamp').groupby('spot_id').last().reset_index()
        return latest
    except Exception as e:
        print(f"Error loading data: {e}")
        return pd.DataFrame()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/api/availability')
def api_availability():
    """Returns real-time availability aggregated by zone, adding small random noise to simulate 'live' data updates."""
    df = get_latest_data()
    if df.empty:
        return jsonify({"error": "No data available"}), 500
        
    zones = df.groupby('zone').apply(lambda x: pd.Series({
        'total_capacity': x['capacity'].sum(),
        # Add random jitter between -2 and 2 spots to simulate live changes
        'available': max(0, int(x['available_spots'].sum() + np.random.randint(-2, 3))),
        'lat': x['latitude'].mean(),
        'lon': x['longitude'].mean()
    })).reset_index()
    
    zones['occupancy_rate'] = round(1 - (zones['available'] / zones['total_capacity']), 2)
    
    return jsonify(zones.to_dict(orient='records'))

@app.route('/api/recommend', methods=['POST'])
def api_recommend():
    data = request.json
    lat = float(data.get('lat', 40.7500))
    lon = float(data.get('lon', -73.9900))
    
    recs = get_recommendations(lat, lon, top_n=3)
    return jsonify(recs)

@app.route('/api/hourly_trend')
def api_hourly_trend():
    """Generates hourly trend grouped by zone for chart.js"""
    try:
        df = pd.read_csv("data/parking_data.csv")
        # Get last 24 records per zone representing hours
        trend = df.groupby(['zone', 'hour'])['occupancy_rate'].mean().reset_index()
        result = {}
        for zone in trend['zone'].unique():
            z_data = trend[trend['zone'] == zone].sort_values('hour')
            result[zone] = z_data['occupancy_rate'].tolist()
            
        labels = [f"{i}:00" for i in range(24)]
        return jsonify({"labels": labels, "datasets": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/pois')
def api_pois():
    """Returns static Points of Interest (Gas Stations and Tourist Places) in Jalandhar."""
    pois = {
        "gas_stations": [
            {"name": "Indian Oil", "lat": 31.3200, "lon": 75.5800},
            {"name": "Bharat Petroleum", "lat": 31.3300, "lon": 75.5700},
            {"name": "HP Petrol Pump", "lat": 31.3150, "lon": 75.5900}
        ],
        "tourist_places": [
            {"name": "Wonderland Theme Park", "lat": 31.2858, "lon": 75.5342},
            {"name": "Devi Talab Mandir", "lat": 31.3414, "lon": 75.5841},
            {"name": "Pushpa Gujral Science City", "lat": 31.3831, "lon": 75.4578},
            {"name": "Rangla Punjab Haveli", "lat": 31.2982, "lon": 75.6426}
        ]
    }
    return jsonify(pois)

# Trigger Flask reload for new Jalandhar models
if __name__ == '__main__':
    app.run(debug=True, port=5000)
