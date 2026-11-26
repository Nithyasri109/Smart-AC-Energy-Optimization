import os
import sys

# Ensure project root is in python path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.database.db import init_db
from backend.services.ml_service import ml_service
from backend.routes import sensor, prediction, model_info

app = FastAPI(
    title="Smart AC Energy Optimization API",
    description="IoT and Deep Neural Network (DNN) backend API for AC energy prediction and setpoint optimization",
    version="1.0.0"
)

# Enable CORS for React frontend (Vite default port 5173 or any port)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Database on Startup
@app.on_event("startup")
def startup_event():
    init_db()
    print("[FastAPI] SQLite Database initialized.")
    try:
        ml_service.initialize()
        print("[FastAPI] DNN Model loaded successfully.")
    except Exception as e:
        print(f"[FastAPI] Warning loading DNN Model: {e}")

# Include Routers
app.include_router(sensor.router)
app.include_router(prediction.router)
app.include_router(model_info.router)

# Mount models directory for serving generated evaluation plots
MODELS_DIR = os.path.join(BASE_DIR, "models")
if os.path.exists(MODELS_DIR):
    app.mount("/static/models", StaticFiles(directory=MODELS_DIR), name="model_plots")

@app.get("/")
def root_status():
    return {
        "system": "Smart Air-Conditioner Energy Optimization Backend",
        "status": "online",
        "model_loaded": ml_service.predictor is not None,
        "database": "connected",
        "docs_url": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
