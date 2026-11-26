import os
import json
import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

def evaluate_model(model, X_test, y_test, history=None, save_plots=True, models_dir="models"):
    os.makedirs(models_dir, exist_ok=True)
    
    # Predict test data
    y_pred = model.predict(X_test).flatten()
    
    # Calculate regression metrics
    mae = float(mean_absolute_error(y_test, y_pred))
    mse = float(mean_squared_error(y_test, y_pred))
    rmse = float(np.sqrt(mse))
    r2 = float(r2_score(y_test, y_pred))
    
    metrics = {
        'mae': round(mae, 4),
        'mse': round(mse, 4),
        'rmse': round(rmse, 4),
        'r2': round(r2, 4),
        'architecture': 'Input(13) -> Dense(64, relu) -> Dense(32, relu) -> Dense(16, relu) -> Output Dense(1)',
        'num_test_samples': int(len(y_test))
    }
    
    print("\n" + "="*40)
    print("      DNN MODEL EVALUATION METRICS     ")
    print("="*40)
    print(f"Mean Absolute Error (MAE)  : {metrics['mae']:.4f} kWh")
    print(f"Mean Squared Error (MSE)   : {metrics['mse']:.4f}")
    print(f"Root Mean Sq Error (RMSE)  : {metrics['rmse']:.4f} kWh")
    print(f"R-squared Score (R²)       : {metrics['r2']:.4f}")
    print("="*40 + "\n")
    
    # Save metrics JSON
    metrics_path = os.path.join(models_dir, "model_metrics.json")
    with open(metrics_path, "w") as f:
        json.dump(metrics, f, indent=2)
    print(f"[Evaluation] Saved evaluation metrics to {metrics_path}")
    
    if save_plots:
        # 1. Training & Validation Loss Plot
        if history is not None and hasattr(history, 'history'):
            plt.figure(figsize=(8, 5))
            plt.plot(history.history['loss'], label='Training Loss (MSE)', color='#3b82f6', linewidth=2)
            if 'val_loss' in history.history:
                plt.plot(history.history['val_loss'], label='Validation Loss (MSE)', color='#f59e0b', linewidth=2, linestyle='--')
            plt.title('DNN Training and Validation Loss', fontsize=14, fontweight='bold', pad=12)
            plt.xlabel('Epoch', fontsize=12)
            plt.ylabel('Loss (MSE)', fontsize=12)
            plt.legend(fontsize=11)
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            loss_plot_path = os.path.join(models_dir, "training_loss.png")
            plt.savefig(loss_plot_path, dpi=150)
            plt.close()
            print(f"[Evaluation] Saved training loss plot to {loss_plot_path}")
            
        # 2. Actual vs Predicted Plot
        plt.figure(figsize=(8, 6))
        plt.scatter(y_test, y_pred, alpha=0.5, color='#10b981', edgecolors='k', s=30, label='Test Samples')
        
        # Diagonal reference line
        min_val = min(y_test.min(), y_pred.min())
        max_val = max(y_test.max(), y_pred.max())
        plt.plot([min_val, max_val], [min_val, max_val], 'r--', linewidth=2, label='Ideal Prediction (Y = X)')
        
        plt.title(f'Actual vs Predicted Energy (R² = {r2:.4f})', fontsize=14, fontweight='bold', pad=12)
        plt.xlabel('Actual Energy Consumption (kWh)', fontsize=12)
        plt.ylabel('Predicted Energy Consumption (kWh)', fontsize=12)
        plt.legend(fontsize=11)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        pred_plot_path = os.path.join(models_dir, "actual_vs_predicted.png")
        plt.savefig(pred_plot_path, dpi=150)
        plt.close()
        print(f"[Evaluation] Saved actual vs predicted plot to {pred_plot_path}")
        
    return metrics
