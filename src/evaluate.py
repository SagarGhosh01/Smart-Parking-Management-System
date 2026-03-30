import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import numpy as np

def evaluate_models(rf_model, gb_model, test_data, importance, filepath="models/evaluation_report.txt"):
    """
    Evaluates models and saves a report.
    """
    X_test, y_test = test_data
    
    # RF Predictions
    rf_preds = rf_model.predict(X_test)
    rf_mae = mean_absolute_error(y_test, rf_preds)
    rf_rmse = np.sqrt(mean_squared_error(y_test, rf_preds))
    rf_r2 = r2_score(y_test, rf_preds)
    
    # GB Predictions
    gb_preds = gb_model.predict(X_test)
    gb_mae = mean_absolute_error(y_test, gb_preds)
    gb_rmse = np.sqrt(mean_squared_error(y_test, gb_preds))
    gb_r2 = r2_score(y_test, gb_preds)
    
    report = f"--- SMART PARKING AI - EVALUATION REPORT ---\n\n"
    report += "1. Random Forest Regressor\n"
    report += f"   - MAE  : {rf_mae:.2f} spots\n"
    report += f"   - RMSE : {rf_rmse:.2f} spots\n"
    report += f"   - R2   : {rf_r2:.4f}\n\n"
    
    report += "2. Gradient Boosting Regressor\n"
    report += f"   - MAE  : {gb_mae:.2f} spots\n"
    report += f"   - RMSE : {gb_rmse:.2f} spots\n"
    report += f"   - R2   : {gb_r2:.4f}\n\n"
    
    report += "3. Feature Importance (Top 5)\n"
    for idx, row in importance.head(5).iterrows():
        report += f"   - {row['Feature']:<15}: {row['Importance']:.4f}\n"
        
    with open(filepath, 'w') as f:
        f.write(report)
        
    return report
