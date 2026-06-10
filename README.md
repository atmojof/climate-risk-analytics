# IndoClimate RiskShield: Climate Risk Analytics Indonesia

IndoClimate RiskShield is an interactive full-stack geospatial GIS web application designed to assess localized climate vulnerability, map historical flood zones, and evaluate adaptation strategies. 

It is built with a **FastAPI** backend and a custom **Leaflet.js + Tailwind CSS** frontend map interface.

## 🌟 Key Features

1. **Geospatial Map Layers**: Integrates Leaflet.js rendering CartoDB Dark Matter base maps, plotting weather monitoring stations (blue nodes) and critical flood hazard boundaries (red polygons) for Jakarta, Semarang, and Surabaya.
2. **Climate Vulnerability Index (CVI)**: Calculates localized climate risks based on coordinates using weighted environmental parameters:
   $$\text{CVI} = 0.4 \times \text{Elevation Score} + 0.3 \times \text{Coastal Proximity Score} + 0.2 \times \text{Subsidence Score} + 0.1 \times \text{Rainfall Factor}$$
3. **Land Subsidence Tracking**: Models local soil compaction and sinking rates (e.g. Jakarta Pluit sinking at ~6.5cm/year, Semarang at ~5.0cm/year) to project long-term vulnerability.
4. **Interactive GIS Querying**: Enables users to click anywhere on the Indonesian map to automatically retrieve coordinate assessments, qualitative risk tiers (Extreme, High, Moderate, Low), and recommended infrastructure adaptation policies.

## 🛠️ Technology Stack
- **Backend**: FastAPI (Python), Uvicorn
- **Geospatial Mapping**: Leaflet.js API (loaded via CDN)
- **Frontend Design**: Tailwind CSS (styling), Vanilla JS (ES6)
- **Data Computations**: NumPy, Pandas

## 📁 Repository Structure
```
climate-risk-analytics/
│
├── utils/
│   └── risk_engine.py      # GIS data stores, CVI scoring, & Haversine distance
│
├── static/                 # Web Assets
│   ├── index.html          # Dashboard HTML with Leaflet layout
│   ├── styles.css          # Map popup & container overrides
│   └── app.js              # Leaflet maps event listener & API fetches
│
├── main.py                 # FastAPI web application entrypoint
├── Dockerfile              # Container deployment configuration
├── requirements.txt        # Python library requirements
└── README.md               # Documentation (this file)
```

## 🚀 Setup and Launch

### Local Deployment
1. Install Python packages:
   ```bash
   pip install -r requirements.txt
   ```
2. Start the FastAPI web application:
   ```bash
   python main.py
   ```
3. Navigate to `http://127.0.0.1:8000` in your web browser.

### Docker Deployment
1. Build the Docker image:
   ```bash
   docker build -t climate-risk-analytics .
   ```
2. Run the container:
   ```bash
   docker run -p 8000:8000 climate-risk-analytics
   ```
3. Open `http://localhost:8000` in your browser.
