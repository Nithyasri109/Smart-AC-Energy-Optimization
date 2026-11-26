import os
import json
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

router = APIRouter(prefix="/api/model", tags=["DNN Model Performance"])

METRICS_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../models/model_metrics.json"))
MODELS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../models"))

@router.get("/metrics")
def get_model_metrics():
    """
    Returns actual trained DNN model metrics (MAE, MSE, RMSE, R²) and architecture specs.
    """
    if not os.path.exists(METRICS_PATH):
        raise HTTPException(
            status_code=404,
            detail="Model metrics not found. Please train the model using ml/train_model.py first."
        )
        
    try:
        with open(METRICS_PATH, "r") as f:
            metrics = json.load(f)
        return {
            "status": "success",
            "model_name": "Deep Neural Network (Regression)",
            "metrics": metrics
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read model metrics: {str(e)}")

@router.get("/plots/{plot_type}")
def get_model_plot(plot_type: str):
    """
    Returns plot images generated during model evaluation ('training_loss' or 'actual_vs_predicted').
    """
    filename_map = {
        "training_loss": "training_loss.png",
        "actual_vs_predicted": "actual_vs_predicted.png"
    }
    
    if plot_type not in filename_map:
        raise HTTPException(status_code=400, detail="Invalid plot type. Choose 'training_loss' or 'actual_vs_predicted'.")
        
    plot_path = os.path.join(MODELS_DIR, filename_map[plot_type])
    if not os.path.exists(plot_path):
        raise HTTPException(status_code=404, detail=f"Plot file {plot_type}.png not found.")
        
    return FileResponse(plot_path, media_type="image/png")
