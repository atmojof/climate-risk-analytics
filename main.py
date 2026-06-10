from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
import os
import sys

sys.path.append(os.path.dirname(__file__))

from utils.risk_engine import get_stations_data, get_hazards_data, assess_coordinate_climate_risk

app = FastAPI(
    title="Climate Risk Analytics API",
    description="REST API for geospatial climate hazard mapping and localized CVI calculation.",
    version="1.0.0"
)

# Input Schema for coordinate assessment
class RiskAssessmentRequest(BaseModel):
    latitude: float = Field(..., ge=-11.0, le=6.0, description="Latitude inside Indonesia boundary")
    longitude: float = Field(..., ge=95.0, le=141.0, description="Longitude inside Indonesia boundary")

@app.get("/api/stations")
def get_stations():
    """Retrieve weather monitoring stations dataset."""
    return get_stations_data()

@app.get("/api/hazards")
def get_hazards():
    """Retrieve historical flood zones bounding coordinates."""
    return get_hazards_data()

@app.post("/api/assess-risk")
def assess_risk(req: RiskAssessmentRequest):
    """Assess climate risk for specific coordinates."""
    try:
        assessment = assess_coordinate_climate_risk(req.latitude, req.longitude)
        return assessment
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# Serve HTML Frontend
@app.get("/")
def serve_index():
    return FileResponse(os.path.join(os.path.dirname(__file__), 'static', 'index.html'))

# Mount static folder
app.mount("/static", StaticFiles(directory=os.path.join(os.path.dirname(__file__), 'static')), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
