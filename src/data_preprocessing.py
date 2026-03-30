import pandas as pd
import numpy as np

def load_and_preprocess(filepath):
    """Loads parking data and performs preprocessing."""
    df = pd.read_csv(filepath)
    
    # Parse timestamps
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Add time-based features
    df['is_peak_hour'] = df['hour'].apply(lambda x: 1 if (8 <= x <= 10) or (17 <= x <= 19) else 0)
    
    # One-hot encode categorical features for regression
    # 'zone' is categorical
    df_encoded = pd.get_dummies(df, columns=['zone'], drop_first=False)
    
    return df, df_encoded
