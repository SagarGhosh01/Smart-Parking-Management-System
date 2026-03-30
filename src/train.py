import os
import joblib
import pandas as pd
from data_preprocessing import load_and_preprocess
from clustering import train_clustering_model
from regression import train_regression_models
from evaluate import evaluate_models

def main():
    print("🚗 Starting Smart Parking ML Pipeline...")
    
    # Paths
    data_path = "data/parking_data.csv"
    models_dir = "models"
    os.makedirs(models_dir, exist_ok=True)
    
    print(f"\n1. Loading and preprocessing data from {data_path}...")
    df, df_encoded = load_and_preprocess(data_path)
    print(f"   Shape of raw data: {df.shape}")
    print(f"   Shape of encoded data: {df_encoded.shape}")
    
    print("\n2. Training Clustering Model (Parking Zones)...")
    kmeans, scaler, spot_metrics = train_clustering_model(df, n_clusters=5)
    
    print("\n3. Training Regression Models (Availability Prediction)...")
    rf_model, gb_model, test_data, importance, feature_cols = train_regression_models(df_encoded)
    
    print("\n4. Evaluating Models...")
    report = evaluate_models(rf_model, gb_model, test_data, importance, filepath=os.path.join(models_dir, "evaluation_report.txt"))
    print(report)
    
    print("\n5. Saving Models and Artifacts...")
    joblib.dump(kmeans, os.path.join(models_dir, "kmeans_model.joblib"))
    joblib.dump(scaler, os.path.join(models_dir, "scaler.joblib"))
    joblib.dump(rf_model, os.path.join(models_dir, "rf_model.joblib"))
    joblib.dump(gb_model, os.path.join(models_dir, "gb_model.joblib"))
    joblib.dump(feature_cols, os.path.join(models_dir, "feature_cols.joblib"))
    
    # Save the spot clusters mapping
    spot_metrics[['spot_id', 'cluster']].to_csv(os.path.join(models_dir, "spot_clusters.csv"), index=False)
    
    print("✅ Pipeline Completed Successfully!")

if __name__ == "__main__":
    main()
