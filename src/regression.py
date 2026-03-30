import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor

def train_regression_models(df_encoded):
    """
    Trains regression models to predict available spots based on time and location features.
    """
    # Features (X) and Target (y)
    # Using 'available_spots' as primary target
    features = [
        'capacity', 'hour', 'day_of_week', 'is_weekend', 'weather', 'nearby_event', 'is_peak_hour'
    ]
    
    # Add one-hot encoded zone features
    zone_cols = [col for col in df_encoded.columns if col.startswith('zone_')]
    features.extend(zone_cols)
    
    X = df_encoded[features]
    y = df_encoded['available_spots']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # 1. Random Forest Model
    rf_model = RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42)
    rf_model.fit(X_train, y_train)
    
    # 2. Gradient Boosting Model
    gb_model = GradientBoostingRegressor(n_estimators=100, learning_rate=0.1, max_depth=5, random_state=42)
    gb_model.fit(X_train, y_train)
    
    # Feature Importance for RF
    importance = pd.DataFrame({
        'Feature': X.columns,
        'Importance': rf_model.feature_importances_
    }).sort_values(by='Importance', ascending=False)
    
    return rf_model, gb_model, (X_test, y_test), importance, features
