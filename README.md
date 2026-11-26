# Smart Air-Conditioner Energy Optimization using IoT and Deep Neural Network (DNN)

An end-to-end full-stack IoT and Deep Learning academic project designed to monitor indoor climate metrics and AC electrical power consumption, predict real-time energy usage using a trained Keras Deep Neural Network (DNN), and dynamically calculate comfort-constrained setpoint optimization recommendations.

---

## 📌 System Architecture

```mermaid
graph TD
    A[IoT Hardware Sensors / ESP32] -->|HTTP POST Telemetry JSON| C[FastAPI Backend REST API]
    B[IoT Python Simulator] -->|HTTP POST Telemetry JSON| C
    C --> D[Data Preprocessing & Scaling Pipeline]
    D --> E[Trained Keras Deep Neural Network DNN Model]
    E --> F[Energy Consumption Prediction kWh]
    F --> G[AC Optimization Service]
    G --> H[SQLite Database Storage]
    G --> I[Recommended Setpoint & Savings %]
    C --> J[React.js + Vite Dashboard UI]
```

---

## 🎯 Objectives
- **IoT Telemetry Collection:** Ingest indoor temperature, indoor humidity, outdoor temperature, outdoor humidity, room occupancy, AC setpoint, fan speed, and electrical power consumption in real time.
- **Deep Neural Network Regression:** Predict energy consumption ($\text{kWh}$) based on complex, non-linear environmental and operational interactions.
- **AI-Driven AC Optimization:** Evaluate candidate setpoints against trained model weights within a configurable comfort range (23°C – 26°C) to recommend energy-saving thermostat settings without compromising comfort.
- **Interactive Dashboard:** Visualize live climate telemetry, prediction confidence, recommendation actions, historical trends, and model performance metrics.

---

## 🛠️ Technology Stack

| Layer | Technology |
| :--- | :--- |
| **Frontend** | React.js (v18), Vite, JavaScript (ES6+), Vanilla CSS (Glassmorphism), Recharts, Lucide Icons |
| **Backend** | Python 3.12, FastAPI, Uvicorn, SQLAlchemy |
| **Machine Learning** | TensorFlow / Keras, NumPy, Pandas, Scikit-learn, StandardScaler, Joblib, Matplotlib |
| **Database** | SQLite (ORM structured for PostgreSQL/MongoDB migration) |
| **IoT / Hardware** | ESP32, DHT22 (Temp/Humidity), PIR (Occupancy), PZEM-004T (AC Power Draw), C++/Arduino Firmware |

---

## 📊 Dataset & Preprocessing

- **Dataset File:** `data/ac_energy_dataset.csv`
- **Samples:** 2,500 physics-grounded synthetic records covering multi-variable climate fluctuations.
- **Features (13):** `room_temperature`, `room_humidity`, `outside_temperature`, `outside_humidity`, `occupancy`, `ac_setpoint`, `ac_mode`, `fan_speed`, `time_of_day`, `day_of_week`, `previous_power`, `ac_runtime`, `power_consumption`.
- **Target:** `energy_consumption_kwh`.
- **Preprocessing:** Missing value imputation, feature scaling using `StandardScaler`, and saving artifact to `models/scaler.pkl`.

---

## 🧠 DNN Model Architecture & Training

```
Input Layer (13 Features)
       ↓
Dense Layer 1 (64 Neurons, ReLU)
       ↓
Dense Layer 2 (32 Neurons, ReLU)
       ↓
Dense Layer 3 (16 Neurons, ReLU)
       ↓
Output Layer (1 Neuron, Linear Activation -> Energy kWh)
```

- **Loss Function:** Mean Squared Error (MSE)
- **Optimizer:** Adam ($\text{learning\_rate} = 0.001$)
- **Callbacks:** `EarlyStopping` (patience = 15), `ReduceLROnPlateau`
- **Saved Model:** `models/ac_energy_model.keras`
- **Evaluation Metrics:**
  - **R² Score:** `0.9931` (99.31% variance explained)
  - **MAE:** `0.4265 kWh`
  - **RMSE:** `0.5631 kWh`
  - **MSE:** `0.3171`

---

## ⚙️ Optimization & Setpoint Recommendation Logic

For candidate setpoints in comfort range $[23.0^\circ\text{C}, 26.0^\circ\text{C}]$:
1. Maintain constant room climate telemetry.
2. Substitute candidate setpoints into the feature payload.
3. Perform inference through trained DNN model weights.
4. Select setpoint $S_{opt} = \arg\min (\text{Predicted Energy})$.
5. Calculate energy savings:
   $$\text{Saving (kWh)} = \text{Pred}_{\text{current}} - \text{Pred}_{\text{opt}}$$
   $$\text{Saving (\%)} = \left(\frac{\text{Saving (kWh)}}{\text{Pred}_{\text{current}}}\right) \times 100$$

---

## 🌐 API Endpoints Summary

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/sensor/latest` | Get latest telemetry reading, prediction & recommendation |
| `POST` | `/api/sensor/data` | Ingest sensor data (ESP32 or Simulator) |
| `POST` | `/api/predict` | Direct DNN energy inference endpoint |
| `GET` | `/api/prediction/latest` | Get latest prediction object |
| `GET` | `/api/recommendation` | Get latest recommendation object |
| `POST` | `/api/recommendation/apply` | Simulate setting recommendation back to AC thermostat |
| `GET` | `/api/history` | Get telemetry and prediction history (`today`, `7d`, `30d`) |
| `GET` | `/api/model/metrics` | Get trained DNN metrics (MAE, MSE, RMSE, R²) |
| `GET` | `/api/model/plots/{type}` | Get evaluation plots (`training_loss` or `actual_vs_predicted`) |

---

## 🚀 How to Run the Project

### 1. Setup Python Virtual Environment & Train DNN

```bash
# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Train DNN Model & Generate Artifacts
python ml/train_model.py
```

### 2. Start FastAPI Backend

```bash
# In active venv
uvicorn backend.main:app --reload --port 8000
```

### 3. Start IoT Telemetry Simulator (In new terminal)

```bash
source venv/bin/activate
python iot/simulator.py
```

### 4. Start React Frontend Dashboard (In new terminal)

```bash
cd frontend
npm install
npm run dev
```

Open browser at `http://localhost:5173`.

---

## 🔌 ESP32 Physical Hardware Integration

1. Flash firmware file `iot/esp32/smart_ac_esp32.ino` via Arduino IDE.
2. Connect sensors:
   - **DHT22** (Temp/Humidity) -> GPIO 4
   - **PIR** (Occupancy) -> GPIO 15
   - **PZEM-004T** (Power) -> RX2 (GPIO 16), TX2 (GPIO 17)
3. Set WiFi credentials (`WIFI_SSID`, `WIFI_PASSWORD`) and backend API URL (`http://<SERVER_IP>:8000/api/sensor/data`).
4. ESP32 will automatically transmit readings every 5 seconds to the backend pipeline.

---

## 🔮 Future Improvements
- Multi-zone thermal modeling for whole-building AC management.
- Integration of Reinforcement Learning (Deep Q-Learning) for adaptive continuous setpoint control.
- Wireless IR remote transmitter hardware integration on ESP32 to directly adjust physical AC unit thermostat buttons.
