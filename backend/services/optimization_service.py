import copy
from backend.services.ml_service import ml_service

def calculate_ac_recommendation(sensor_reading_dict, comfort_min=23.0, comfort_max=26.0):
    """
    Evaluates candidate setpoints against the trained DNN model to recommend the most energy-efficient setpoint
    within the specified comfort range (default: 23°C to 26°C).
    """
    current_setpoint = float(sensor_reading_dict.get('ac_setpoint', 22.0))
    room_temp = float(sensor_reading_dict.get('room_temperature', 25.0))
    
    # Predict energy consumption for current setpoint
    current_predicted_energy, _ = ml_service.predict(sensor_reading_dict)
    
    # Candidate setpoints to evaluate: 20°C to 27°C
    candidate_setpoints = [20.0, 21.0, 22.0, 23.0, 24.0, 25.0, 26.0, 27.0]
    
    # Filter candidates by comfort range
    # Also adjust min comfort: setpoint should not be significantly higher than room temp if cooling is needed
    valid_candidates = [sp for sp in candidate_setpoints if comfort_min <= sp <= comfort_max]
    if not valid_candidates:
        valid_candidates = [24.0] # Fallback to standard comfort setting 24°C
        
    predictions_map = {}
    
    for sp in valid_candidates:
        modified_dict = copy.deepcopy(sensor_reading_dict)
        modified_dict['ac_setpoint'] = sp
        
        # Recalculate estimated dynamic power draw for candidate setpoint to feed realistic payload
        # Compressor workload decreases as setpoint increases towards room temp
        temp_diff = max(0.0, room_temp - sp)
        base_power = float(sensor_reading_dict.get('power_consumption', 1.5))
        # Estimate power change (~0.12 kW per °C setpoint delta)
        curr_diff = max(0.0, room_temp - current_setpoint)
        estimated_sp_power = max(0.2, base_power + (temp_diff - curr_diff) * 0.12)
        modified_dict['power_consumption'] = estimated_sp_power
        
        pred_kwh, _ = ml_service.predict(modified_dict)
        predictions_map[sp] = pred_kwh

    # Find candidate setpoint with minimum energy consumption
    best_setpoint = min(predictions_map, key=predictions_map.get)
    recommended_energy = predictions_map[best_setpoint]
    
    # Calculate savings
    saving_kwh = max(0.0, current_predicted_energy - recommended_energy)
    if current_predicted_energy > 0:
        saving_percent = (saving_kwh / current_predicted_energy) * 100.0
    else:
        saving_percent = 0.0
        
    saving_kwh = round(saving_kwh, 3)
    saving_percent = round(saving_percent, 1)
    
    # Craft clear natural language recommendation message
    if best_setpoint == current_setpoint:
        text = f"Your current AC setpoint ({current_setpoint:.0f}°C) is already optimized for maximum energy efficiency within the {comfort_min:.0f}°C-{comfort_max:.0f}°C comfort range."
    elif best_setpoint > current_setpoint:
        text = f"Increase AC setpoint from {current_setpoint:.0f}°C to {best_setpoint:.0f}°C to potentially reduce predicted energy consumption by ~{saving_percent}% ({saving_kwh} kWh) while maintaining room comfort."
    else:
        text = f"Adjust AC setpoint to {best_setpoint:.0f}°C for optimal comfort and thermal balance."
        
    return {
        "current_setpoint": current_setpoint,
        "recommended_setpoint": best_setpoint,
        "current_predicted_energy": current_predicted_energy,
        "recommended_predicted_energy": recommended_energy,
        "estimated_saving_kwh": saving_kwh,
        "estimated_saving_percent": saving_percent,
        "comfort_range": f"{comfort_min:.0f}°C - {comfort_max:.0f}°C",
        "recommendation_text": text,
        "candidate_evaluations": predictions_map
    }
