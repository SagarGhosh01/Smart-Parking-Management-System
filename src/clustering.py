import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

def train_clustering_model(df, n_clusters=5):
    """
    Trains a KMeans clustering model on the parking zones based on spatial and usage features.
    """
    # Group by spot_id to get average metrics
    spot_metrics = df.groupby(['spot_id', 'zone', 'latitude', 'longitude']).agg({
        'occupancy_rate': 'mean',
        'revenue': 'mean',
        'capacity': 'first'
    }).reset_index()
    
    # Features for clustering (location + usage)
    features = ['latitude', 'longitude', 'occupancy_rate', 'revenue']
    X = spot_metrics[features]
    
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init='auto')
    spot_metrics['cluster'] = kmeans.fit_predict(X_scaled)
    
    # Calculate cluster centroids to assign meaningful labels later
    centroids = kmeans.cluster_centers_
    
    return kmeans, scaler, spot_metrics
