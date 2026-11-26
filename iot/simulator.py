import time
import math
import random
import requests
import datetime

API_URL = "http://127.0.0.1:8000/api/sensor/data"

def run_iot_simulator(interval_seconds=4, max_cycles=None):
    print("="*60)
    print("      IoT SENSOR DATA SIMULATOR FOR SMART AC SYSTEM     ")
    print("="*60)
    print(f"Sending telemetry data to target backend: {API_URL}")
    print("Press Ctrl+C to terminate simulator at any time.\n")
    
    cycle = 0
    
    # Base simulation state variables
    room_temp = 27.5
    room_humidity = 62.0
    ac_setpoint = 22.0
    occupancy = 2
    fan_speed = 2
    ac_mode = 0 # 0: Cool
    ac_runtime = 35.0
    
    while True:
        try:
            cycle += 1
            now = datetime.datetime.now()
            hour = now.hour + now.minute / 60.0
            day_of_week = now.weekday()
            
            # Outside temp varies naturally throughout day (peak in afternoon)
            outside_temp = round(30.0 + 5.0 * math.sin((hour - 9) / 24.0 * 2 * math.pi) + random.uniform(-0.5, 0.5), 1)
            outside_humidity = round(70.0 - (outside_temp - 25.0) * 1.5 + random.uniform(-2, 2), 1)
            outside_humidity = max(35.0, min(95.0, outside_humidity))
            
            # Thermal dynamics: Room temp drifts toward outside temp, but cooling pulls it down to setpoint
            cooling_delta = max(0.0, room_temp - ac_setpoint)
            heat_gain = (outside_temp - room_temp) * 0.05 + occupancy * 0.08
            cooling_rate = cooling_delta * 0.18
            
            room_temp = round(room_temp + heat_gain - cooling_rate + random.uniform(-0.15, 0.15), 1)
            room_temp = max(18.0, min(38.0, room_temp))
            
            # Indoor humidity decreases as AC operates
            room_humidity = round(room_humidity + random.uniform(-0.4, 0.4), 1)
            room_humidity = max(40.0, min(75.0, room_humidity))
            
            # Occupancy slight randomness
            if random.random() < 0.15:
                occupancy = max(0, min(8, occupancy + random.choice([-1, 1])))
                
            # Power consumption model (kW)
            temp_diff = max(0.0, room_temp - ac_setpoint)
            base_compressor = 0.8 + 0.3 * temp_diff + occupancy * 0.1
            power_consumption = round(base_compressor + random.uniform(-0.08, 0.08), 2)
            power_consumption = max(0.2, min(4.2, power_consumption))
            
            ac_runtime += (interval_seconds / 60.0)
            
            payload = {
                "room_temperature": room_temp,
                "room_humidity": room_humidity,
                "outside_temperature": outside_temp,
                "outside_humidity": outside_humidity,
                "occupancy": occupancy,
                "ac_setpoint": ac_setpoint,
                "ac_mode": ac_mode,
                "fan_speed": fan_speed,
                "power_consumption": power_consumption,
                "ac_runtime": round(ac_runtime, 1),
                "source": "simulator"
            }
            
            response = requests.post(API_URL, json=payload, timeout=5)
            
            if response.status_code == 200:
                res_data = response.json().get("data", {})
                pred_energy = res_data.get("prediction", {}).get("predicted_energy_kwh", "N/A")
                rec = res_data.get("recommendation", {})
                rec_sp = rec.get("recommended_setpoint", "N/A")
                saving = rec.get("estimated_saving_percent", "N/A")
                
                print(f"[{now.strftime('%H:%M:%S')}] Cycle #{cycle:03d} | "
                      f"Room: {room_temp}°C | Hum: {room_humidity}% | "
                      f"Power: {power_consumption} kW | "
                      f"DNN Energy Pred: {pred_energy} kWh | "
                      f"Rec Setpoint: {rec_sp}°C (Save ~{saving}%)")
            else:
                print(f"[{now.strftime('%H:%M:%S')}] Failed to post data: HTTP {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            print(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] Waiting for FastAPI backend to start on {API_URL}...")
        except Exception as e:
            print(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] Simulator error: {e}")
            
        if max_cycles and cycle >= max_cycles:
            break
            
        time.sleep(interval_seconds)

if __name__ == "__main__":
    run_iot_simulator()
