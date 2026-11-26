import os
import sys

# Ensure base project path is in sys.path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau

from data.generate_dataset import generate_ac_dataset
from ml.preprocessing import get_train_test_split
from ml.evaluate import evaluate_model

DATASET_PATH = os.path.join(BASE_DIR, "data", "ac_energy_dataset.csv")
MODEL_SAVE_PATH = os.path.join(BASE_DIR, "models", "ac_energy_model.keras")

def build_dnn_model(input_dim):
    """
    Builds the Keras Deep Neural Network regression model as specified in requirements:
    Input -> Dense(64, relu) -> Dense(32, relu) -> Dense(16, relu) -> Dense(1, linear)
    """
    model = Sequential([
        Dense(64, activation='relu', input_shape=(input_dim,), name='dense_input_64'),
        Dense(32, activation='relu', name='dense_hidden_32'),
        Dense(16, activation='relu', name='dense_hidden_16'),
        Dense(1, activation='linear', name='energy_output')
    ])
    
    optimizer = tf.keras.optimizers.Adam(learning_rate=0.001)
    model.compile(optimizer=optimizer, loss='mse', metrics=['mae'])
    return model

def main():
    print("="*50)
    print(" Smart AC Energy Optimization - DNN Training Pipeline ")
    print("="*50)
    
    # 1. Generate dataset if not present
    if not os.path.exists(DATASET_PATH):
        print("[Dataset] Generating synthetic AC dataset...")
        os.makedirs(os.path.dirname(DATASET_PATH), exist_ok=True)
        df = generate_ac_dataset(num_samples=2500)
        df.to_csv(DATASET_PATH, index=False)
        print(f"[Dataset] Saved new dataset to {DATASET_PATH}")
    else:
        print(f"[Dataset] Using existing dataset from {DATASET_PATH}")
        
    # 2. Perform Preprocessing and Train/Test Split
    print("[Preprocessing] Preprocessing features and scaling...")
    X_train, X_test, y_train, y_test, scaler, df = get_train_test_split(DATASET_PATH, test_size=0.2, seed=42)
    print(f"[Dataset] Training set size: {X_train.shape[0]} samples, Test set size: {X_test.shape[0]} samples")
    print(f"[Dataset] Input feature dimension: {X_train.shape[1]}")
    
    # 3. Build DNN Model
    print("[Model] Constructing Keras DNN architecture...")
    model = build_dnn_model(input_dim=X_train.shape[1])
    model.summary()
    
    # 4. Callbacks: EarlyStopping & Learning Rate adjustment
    callbacks = [
        EarlyStopping(monitor='val_loss', patience=15, restore_best_weights=True, verbose=1),
        ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=8, min_lr=1e-5, verbose=1)
    ]
    
    # 5. Train Model
    print("[Training] Training Deep Neural Network model...")
    history = model.fit(
        X_train, y_train,
        validation_split=0.2,
        epochs=100,
        batch_size=32,
        callbacks=callbacks,
        verbose=1
    )
    
    # 6. Save Trained Model
    os.makedirs(os.path.dirname(MODEL_SAVE_PATH), exist_ok=True)
    model.save(MODEL_SAVE_PATH)
    print(f"[Model] Saved trained DNN model to {MODEL_SAVE_PATH}")
    
    # 7. Evaluate Model
    metrics = evaluate_model(model, X_test, y_test, history=history, save_plots=True)
    print("[Training] Complete! Model ready for deployment.")

if __name__ == "__main__":
    main()
