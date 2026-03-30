# Smart Parking Management System — Implementation Plan

## Overview
A full-stack ML-based **Smart Parking Management System** that simulates real-time street parking data, applies unsupervised clustering (KMeans) to segment parking zones, uses supervised regression (Random Forest/Gradient Boosting) to predict availability, and presents everything through a **premium Flask web dashboard** with live charts, a heatmap, and a recommendation engine.

## Architecture Diagram

```
e:\Parking System\
├── data/
│   ├── generate_data.py        # Synthetic dataset generator
│   └── parking_data.csv        # Generated dataset
├── models/                     # Saved trained model files (.joblib)
├── src/
│   ├── data_preprocessing.py   # Load, clean, feature-engineer data
│   ├── clustering.py           # KMeans zone clustering
│   ├── regression.py           # RF/GBM availability predictor
│   ├── train.py                # End-to-end training pipeline
│   ├── evaluate.py             # Metrics: silhouette, MAE, RMSE, R²
│   ├── recommendation.py       # Optimal spot suggestion engine
│   └── utils.py                # Shared helpers & config
├── templates/
│   ├── index.html              # Landing page
│   └── dashboard.html          # Live dashboard with charts
├── static/
│   ├── css/style.css           # Premium dark-mode UI
│   └── js/dashboard.js         # Charts.js + live API polling
├── app.py                      # Flask application & REST API
├── requirements.txt
└── README.md
```

---

## Proposed Changes

### Data Layer

#### [NEW] [generate_data.py](file:///e:/Parking%20System/data/generate_data.py)
Generates **~10,000 synthetic records** for 50 parking spots across 5 zones over 30 days.
- Features: `spot_id`, `zone`, `latitude`, `longitude`, `timestamp`, `hour`, `day_of_week`, `is_weekend`, `weather`, `nearby_event`, `occupancy_rate`, `available_spots`, `avg_duration_min`, `revenue`

---

### ML Layer

#### [NEW] [data_preprocessing.py](file:///e:/Parking%20System/src/data_preprocessing.py)
- Load CSV, parse timestamps, handle missing values
- Encode categoricals, scale numerics, add time-based features

#### [NEW] [clustering.py](file:///e:/Parking%20System/src/clustering.py)
- **KMeans clustering** on spatial + usage features
- Elbow method to find optimal k, assigns zone labels
- Outputs cluster centroids and zone-level summaries

#### [NEW] [regression.py](file:///e:/Parking%20System/src/regression.py)
- **Random Forest Regressor** as primary model
- **Gradient Boosting** as secondary/comparison model
- Targets: `available_spots` and `occupancy_rate`
- Feature importance report

#### [NEW] [train.py](file:///e:/Parking%20System/src/train.py)
- Orchestrates full pipeline: load → preprocess → cluster → train → save models

#### [NEW] [evaluate.py](file:///e:/Parking%20System/src/evaluate.py)
- Prints MAE, RMSE, R² for regression; Silhouette score for clustering
- Saves evaluation report to `models/evaluation_report.txt`

#### [NEW] [recommendation.py](file:///e:/Parking%20System/src/recommendation.py)
- Given user location + time, predict availability per spot/zone
- Rank and return top 3 recommendations with estimated walk distance

---

### Web Application Layer

#### [NEW] [app.py](file:///e:/Parking%20System/app.py)
Flask REST API + server-rendered pages:
| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | Landing page |
| `/dashboard` | GET | Main dashboard |
| `/api/availability` | GET | Live availability data (JSON) |
| `/api/predict` | POST | Predict availability for given params |
| `/api/recommend` | POST | Get top parking recommendations |
| `/api/stats` | GET | Zone/cluster statistics |
| `/api/heatmap` | GET | Heatmap data for map overlay |

#### [NEW] [dashboard.html](file:///e:/Parking%20System/templates/dashboard.html)
- Real-time availability cards per zone
- Hourly occupancy trend chart (Chart.js)
- Parking zone cluster map (Leaflet.js with OpenStreetMap)
- Recommendation form with results

#### [NEW] [style.css](file:///e:/Parking%20System/static/css/style.css)
- Dark glassmorphism theme (deep navy + cyan/teal accents)
- Smooth CSS animations on cards, hover glow effects
- Responsive grid layout

#### [NEW] [dashboard.js](file:///e:/Parking%20System/static/js/dashboard.js)
- Polls `/api/availability` every 10 seconds for live updates
- Renders Chart.js line + bar charts
- Renders Leaflet map with zone markers + heatmap overlay

---

### Documentation

#### [NEW] [requirements.txt](file:///e:/Parking%20System/requirements.txt)
```
flask, pandas, numpy, scikit-learn, joblib, matplotlib, seaborn, plotly
```

#### [NEW] [README.md](file:///e:/Parking%20System/README.md)
Setup & run instructions.

---

## Verification Plan

### Automated (Python)
Run from `e:\Parking System\`:

```powershell
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate synthetic dataset
python data/generate_data.py

# 3. Train all ML models and save evaluation report
python src/train.py

# 4. View evaluation metrics
cat models/evaluation_report.txt
```

Expected outputs:
- `data/parking_data.csv` (~10,000 rows)  
- `models/kmeans_model.joblib`, `models/rf_model.joblib`, `models/gb_model.joblib`
- Silhouette score > 0.3, R² > 0.80

### Browser Test (Flask Dashboard)
```powershell
# Start Flask server
python app.py
```
Then open `http://127.0.0.1:5000` in the browser to verify:
- [ ] Landing page loads with project overview
- [ ] Dashboard shows live availability cards per zone
- [ ] Charts render correctly (hourly trend, zone comparison)
- [ ] Leaflet map shows parking zones with color-coded markers
- [ ] Recommendation form returns top 3 spots
- [ ] API endpoints return valid JSON (test via `/api/availability`, `/api/stats`)
