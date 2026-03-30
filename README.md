# ParkAI - Smart Parking Management System

A full-stack, machine learning-driven platform for optimizing street parking management. ParkAI simulates real-time street parking data, performs KMeans spatial clustering, and uses Random Forest regression to predict future availability, displaying everything on a premium dark-mode Flask web dashboard.

## Features
- **Synthetic Data Generation**: Creates ~10,000 realistic parking records incorporating time of day, weather, events, and pricing.
- **ML Clustering**: Segments parking zones by location and usage metrics.
- **Predictive Analytics**: Random Forest model mapping time, weather, and capacity to expected availability.
- **Smart Recommendations**: Suggests the best parking spots based on availability prediction and geographic proximity to a queried location.
- **Live Dashboard**: Interactive web interface with a Leaflet map, Chart.js time-series charts, and live data polling.

## Project Structure
```text
e:/Parking System/
├── app.py                      # Flask web server & APIs
├── data/
│   ├── generate_data.py        # Dataset simulator
│   └── parking_data.csv        # Generated dataset
├── models/                     # Trained ML models and eval reports
├── src/                        # ML Pipeline source code
│   ├── clustering.py           
│   ├── data_preprocessing.py   
│   ├── evaluate.py             
│   ├── recommendation.py       
│   ├── regression.py           
│   └── train.py                # Full pipeline orchestrator
├── static/                     # CSS & JS assets
└── templates/                  # HTML views
```

## Quickstart

**1. Install Dependencies**
```bash
pip install -r requirements.txt
```

**2. Generate Data & Train Models**
```bash
# Generate the dataset (simulates 30 days of data for 50 spots)
python data/generate_data.py

# Train clustering & regression models
python src/train.py
```

**3. Launch Web Dashboard**
```bash
python app.py
```
Then visit `http://127.0.0.1:5000` in your browser.
