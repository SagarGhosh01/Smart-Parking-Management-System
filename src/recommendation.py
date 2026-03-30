import joblib
import pandas as pd
import numpy as np
import os
from datetime import datetime

# Load models safely (they might not exist initially)
models_dir = os.path.join(os.path.dirname(__file__), "..", "models")
try:
    rf_model = joblib.load(os.path.join(models_dir, "rf_model.joblib"))
    feature_cols = joblib.load(os.path.join(models_dir, "feature_cols.joblib"))
    spot_clusters = pd.read_csv(os.path.join(models_dir, "spot_clusters.csv"))
    kmeans = joblib.load(os.path.join(models_dir, "kmeans_model.joblib"))
    scaler = joblib.load(os.path.join(models_dir, "scaler.joblib"))
except Exception as e:
    rf_model, feature_cols, spot_clusters, kmeans, scaler = None, None, None, None, None

def get_recommendations(user_lat, user_lon, current_time=None, top_n=3):
    """
    Suggests optimal parking spots based on predicted availability and proximity.
    """
    if rf_model is None:
        return []
        
    if current_time is None:
        current_time = datetime.now()
        
    # Get all spots from the latest data file to simulate current state
    try:
        df = pd.read_csv(os.path.join(os.path.dirname(__file__), "..", "data", "parking_data.csv"))
        # Get latest record for each spot
        latest_spots = df.sort_values(by='timestamp').groupby('spot_id').last().reset_index()
    except Exception:
        return []

    recommendations = []
    
    for _, spot in latest_spots.iterrows():
        # Distance calculation (simple Euclidean for demo purposes)
        dist = np.sqrt((user_lat - spot['latitude'])**2 + (user_lon - spot['longitude'])**2)
        dist_km = dist * 111.32 # Approx conversion from degrees to km
        
        # Build features for prediction
        input_data = {
            'capacity': spot['capacity'],
            'hour': current_time.hour,
            'day_of_week': current_time.weekday(),
            'is_weekend': 1 if current_time.weekday() >= 5 else 0,
            'weather': 1, # Assume clear
            'nearby_event': 0, # Assume no event
            'is_peak_hour': 1 if (8 <= current_time.hour <= 10) or (17 <= current_time.hour <= 19) else 0
        }
        
        # One hot encode zone
        for col in feature_cols:
            if col.startswith('zone_'):
                zone_name = col.replace('zone_', '')
                input_data[col] = 1 if spot['zone'] == zone_name else 0
                
        # Predict availability
        input_df = pd.DataFrame([input_data])[feature_cols]
        predicted_avail = int(rf_model.predict(input_df)[0])
        predicted_avail = max(0, min(predicted_avail, spot['capacity']))
        
        # Score calculation: Lower is better. Combine distance and inverse availability
        # Penalty if no spots are predicted
        avail_penalty = 100 if predicted_avail == 0 else (1.0 / predicted_avail)
        score = (dist_km * 2) + avail_penalty
        
        recommendations.append({
            'spot_id': spot['spot_id'],
            'zone': spot['zone'],
            'latitude': spot['latitude'],
            'longitude': spot['longitude'],
            'distance_km': round(dist_km, 2),
            'predicted_availability': predicted_avail,
            'score': score
        })
        
    # Sort by score ascending (lower score = better recommendation)
    recommendations.sort(key=lambda x: x['score'])
    
    return recommendations[:top_n]
