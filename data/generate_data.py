import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta

def generate_parking_data(records=10000, days=30, spots=50, random_seed=42):
    np.random.seed(random_seed)
    
    # 5 parking zones in Jalandhar, Punjab with core coordinates
    zones = {
        'Model Town':     ((31.3106, 75.5866), 3.0), # (lat, lon), base_price
        'City Centre':    ((31.3259, 75.5739), 2.5),
        'Cantt Area':     ((31.2934, 75.6200), 1.0),
        'Bus Stand Area': ((31.3142, 75.5855), 5.0),
        'Adarsh Nagar':   ((31.3323, 75.5770), 2.0)
    }
    
    # Generate spots
    spot_info = []
    zone_names = list(zones.keys())
    
    for i in range(1, spots + 1):
        zone = np.random.choice(zone_names)
        base_lat, base_lon = zones[zone][0]
        # add tiny jitter
        lat = base_lat + np.random.normal(0, 0.005)
        lon = base_lon + np.random.normal(0, 0.005)
        capacity = np.random.randint(20, 150)
        base_rate = zones[zone][1]
        
        spot_info.append({
            'spot_id': f'SPOT_{i:03d}',
            'zone': zone,
            'latitude': round(lat, 5),
            'longitude': round(lon, 5),
            'capacity': capacity,
            'base_rate': base_rate
        })
        
    spot_df = pd.DataFrame(spot_info)
    
    # Generate timestamps
    start_date = datetime.now() - timedelta(days=days)
    # Generate random timestamps
    timestamps = [start_date + timedelta(minutes=int(x)) for x in np.random.randint(0, days * 24 * 60, size=records)]
    timestamps.sort()
    
    data = []
    for ts in timestamps:
        spot = spot_df.sample().iloc[0]
        hour = ts.hour
        day_of_week = ts.weekday()
        is_weekend = 1 if day_of_week >= 5 else 0
        
        # Determine demand multiplier based on zone and time
        demand = 0.5 # base
        
        if spot['zone'] == 'City Centre':
            if 8 <= hour <= 18 and not is_weekend: demand = 0.9
            elif is_weekend and 18 <= hour <= 23: demand = 0.8
        elif spot['zone'] == 'Model Town':
            if 10 <= hour <= 21: demand = 0.85
            if is_weekend: demand += 0.1
        elif spot['zone'] == 'Adarsh Nagar' or spot['zone'] == 'Cantt Area':
            if 18 <= hour <= 23 or 0 <= hour <= 7: demand = 0.85
        elif spot['zone'] == 'Bus Stand Area':
            if (7 <= hour <= 9) or (16 <= hour <= 19) and not is_weekend: demand = 0.95
        
        # Add noise
        demand = np.clip(demand + np.random.normal(0, 0.15), 0.0, 1.0)
        
        # Weather feature (1=Clear, 2=Cloudy, 3=Rain, 4=Snow)
        weather = np.random.choice([1, 2, 3, 4], p=[0.6, 0.2, 0.15, 0.05])
        if weather > 2: # Bad weather reduces demand slightly
            demand *= 0.85
            
        # Events
        nearby_event = np.random.choice([0, 1], p=[0.95, 0.05])
        if nearby_event:
            demand = np.clip(demand * 1.5, 0, 1)

        occupancy_rate = round(demand, 2)
        available_spots = int(spot['capacity'] * (1 - occupancy_rate))
        avg_duration_min = int(np.random.normal(120, 30)) if spot['zone'] != 'Train Station' else int(np.random.normal(480, 120))
        revenue = round(occupancy_rate * spot['capacity'] * spot['base_rate'], 2)
        
        data.append({
            'timestamp': ts.strftime('%Y-%m-%d %H:%M:%S'),
            'spot_id': spot['spot_id'],
            'zone': spot['zone'],
            'latitude': spot['latitude'],
            'longitude': spot['longitude'],
            'capacity': spot['capacity'],
            'hour': hour,
            'day_of_week': day_of_week,
            'is_weekend': is_weekend,
            'weather': weather,
            'nearby_event': nearby_event,
            'occupancy_rate': occupancy_rate,
            'available_spots': available_spots,
            'avg_duration_min': max(10, avg_duration_min),
            'revenue': revenue
        })
        
    df = pd.DataFrame(data)
    
    os.makedirs('data', exist_ok=True)
    df.to_csv('data/parking_data.csv', index=False)
    print(f"Generated {len(df)} records for {spots} spots in data/parking_data.csv")

if __name__ == '__main__':
    generate_parking_data()
