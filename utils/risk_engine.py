import numpy as np

# Meteorological stations coordinates
STATIONS = [
    {
        'id': 'STA_001',
        'name': 'Stasiun Kemayoran (Jakarta)',
        'lat': -6.1554,
        'lon': 106.8400,
        'elevation': 4.0,
        'dist_coast': 5.2,
        'avg_rainfall_mm': 1850,
        'subsidence_rate_cm_yr': 5.0,
        'cvi_baseline': 68.5
    },
    {
        'id': 'STA_002',
        'name': 'Stasiun Tanjung Priok (Jakarta)',
        'lat': -6.1012,
        'lon': 106.8834,
        'elevation': 1.5,
        'dist_coast': 0.2,
        'avg_rainfall_mm': 1920,
        'subsidence_rate_cm_yr': 8.0,
        'cvi_baseline': 88.2
    },
    {
        'id': 'STA_003',
        'name': 'Stasiun Ahmad Yani (Semarang)',
        'lat': -6.9726,
        'lon': 110.3789,
        'elevation': 2.0,
        'dist_coast': 0.8,
        'avg_rainfall_mm': 2100,
        'subsidence_rate_cm_yr': 6.0,
        'cvi_baseline': 76.4
    },
    {
        'id': 'STA_004',
        'name': 'Stasiun Perak (Surabaya)',
        'lat': -7.2064,
        'lon': 112.7231,
        'elevation': 2.5,
        'dist_coast': 0.5,
        'avg_rainfall_mm': 1650,
        'subsidence_rate_cm_yr': 1.5,
        'cvi_baseline': 52.1
    }
]

# Historical Flood Hazard zones represented as polygons [lat, lon]
HAZARDS = {
    'Jakarta Pluit / Penjaringan': [
        [-6.1100, 106.7800],
        [-6.1100, 106.8150],
        [-6.1450, 106.8150],
        [-6.1450, 106.7800]
    ],
    'Semarang Utara / Kota Lama': [
        [-6.9450, 110.4100],
        [-6.9450, 110.4500],
        [-6.9700, 110.4500],
        [-6.9700, 110.4100]
    ],
    'Surabaya Kalidami / Dharmahusada': [
        [-7.2450, 112.7400],
        [-7.2450, 112.7750],
        [-7.2750, 112.7750],
        [-7.2750, 112.7400]
    ]
}

def get_stations_data():
    return STATIONS

def get_hazards_data():
    return HAZARDS

def calculate_haversine(lat1, lon1, lat2, lon2):
    """Calculate straight-line distance in km."""
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = np.sin(dlat/2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2)**2
    c = 2 * np.arcsin(np.sqrt(a))
    return c * 6371

def assess_coordinate_climate_risk(lat, lon):
    """
    Calculate the Climate Vulnerability Index (CVI) for any input coordinate.
    CVI maps from 0 (Safe) to 100 (Extreme Risk).
    """
    # 1. Determine distance to nearest weather station
    distances = [calculate_haversine(lat, lon, st['lat'], st['lon']) for st in STATIONS]
    nearest_idx = np.argmin(distances)
    nearest_station = STATIONS[nearest_idx]
    dist_to_station = distances[nearest_idx]
    
    # 2. Proxy local factors based on coordinates
    # Coastal proximity: check distance to Tanjung Priok, Semarang coast, or Perak coast
    coastal_hubs = [(-6.1012, 106.8834), (-6.9726, 110.3789), (-7.2064, 112.7231)]
    dist_to_coast = min(calculate_haversine(lat, lon, ch[0], ch[1]) for ch in coastal_hubs)
    
    # Elev proxy: increases as we go inland (away from coast)
    elevation_est = np.maximum(0.5, dist_to_coast * 3.5 - 0.2)
    
    # Subsidence proxy
    subsidence_rate = 0.0
    if dist_to_coast < 15.0: # Only coastal areas sink rapidly
        # Jakarta area (-6.1 to -6.3 Lat, 106.7 to 107.0 Lon)
        if -6.35 < lat < -6.05 and 106.6 < lon < 107.1:
            subsidence_rate = 6.5 * (1.0 - (dist_to_coast / 15.0))
        # Semarang area
        elif -7.1 < lat < -6.9 and 110.2 < lon < 110.5:
            subsidence_rate = 5.0 * (1.0 - (dist_to_coast / 15.0))
        # Surabaya area
        elif -7.3 < lat < -7.1 and 112.6 < lon < 112.9:
            subsidence_rate = 1.8 * (1.0 - (dist_to_coast / 15.0))
            
    # Calculate CVI score
    # Weights: Elevation (40%), Proximity to Coast (30%), Subsidence rate (20%), Rainfall proxy (10%)
    elev_score = np.clip(100.0 - (elevation_est * 12.0), 0, 100) # Under 8m is high risk
    coast_score = np.clip(100.0 - (dist_to_coast * 15.0), 0, 100) # Under 6km is high risk
    subsidence_score = np.clip(subsidence_rate * 12.5, 0, 100) # 8cm/yr = 100 risk score
    
    cvi = 0.4 * elev_score + 0.3 * coast_score + 0.2 * subsidence_score + 0.1 * (nearest_station['avg_rainfall_mm'] / 2500.0 * 100)
    cvi = np.clip(cvi, 5.0, 98.0)
    
    # Classifications
    if cvi >= 75.0:
        risk_rating = "Extreme Risk"
        color = "#EF4444" # Red
        mitigations = [
            "Mandatory sea wall defenses or local dyke height reinforcement.",
            "Implement automated pumping system upgrades to manage high-tide surges.",
            "Enforce strict zoning regulations prohibiting further commercial construction."
        ]
    elif cvi >= 50.0:
        risk_rating = "High Risk"
        color = "#F59E0B" # Orange
        mitigations = [
            "Upgrade local drainage capacity to handle 100-year rain return events.",
            "Implement bioswales and green retention basins to offset concrete runoffs.",
            "Promote elevated building foundation construction standards."
        ]
    elif cvi >= 25.0:
        risk_rating = "Moderate Risk"
        color = "#3B82F6" # Blue
        mitigations = [
            "Regular inspections of flood gates and urban drainage channels.",
            "Implement rain harvesting incentives for community households."
        ]
    else:
        risk_rating = "Low Risk"
        color = "#10B981" # Green
        mitigations = [
            "Maintain general urban greenery and normal storm drain inspections."
        ]
        
    return {
        'cvi_score': round(float(cvi), 1),
        'risk_rating': risk_rating,
        'color': color,
        'nearest_station': nearest_station['name'],
        'distance_to_station_km': round(float(dist_to_station), 2),
        'estimated_elevation_m': round(float(elevation_est), 1),
        'subsidence_rate_cm_yr': round(float(subsidence_rate), 1),
        'mitigations': mitigations
    }

if __name__ == '__main__':
    # Test assess
    res = assess_coordinate_climate_risk(-6.12, 106.79)
    print("Test Coordinate assessment (Pluit):")
    print(f"CVI: {res['cvi_score']}, Rating: {res['risk_rating']}")
