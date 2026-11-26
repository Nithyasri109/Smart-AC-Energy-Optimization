const BASE_URL = '';

export async function fetchLatestSensor() {
  try {
    const res = await fetch(`${BASE_URL}/api/sensor/latest`);
    if (!res.ok) throw new Error(`HTTP error ${res.status}`);
    return await res.json();
  } catch (err) {
    console.error("fetchLatestSensor error:", err);
    return null;
  }
}

export async function postSensorData(payload) {
  try {
    const res = await fetch(`${BASE_URL}/api/sensor/data`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    if (!res.ok) throw new Error(`HTTP error ${res.status}`);
    return await res.json();
  } catch (err) {
    console.error("postSensorData error:", err);
    return null;
  }
}

export async function predictEnergy(payload) {
  try {
    const res = await fetch(`${BASE_URL}/api/predict`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    if (!res.ok) throw new Error(`HTTP error ${res.status}`);
    return await res.json();
  } catch (err) {
    console.error("predictEnergy error:", err);
    return null;
  }
}

export async function applyRecommendation(targetSetpoint, recommendationId = null) {
  try {
    const res = await fetch(`${BASE_URL}/api/recommendation/apply`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        recommendation_id: recommendationId,
        target_setpoint: targetSetpoint
      })
    });
    if (!res.ok) throw new Error(`HTTP error ${res.status}`);
    return await res.json();
  } catch (err) {
    console.error("applyRecommendation error:", err);
    return null;
  }
}

export async function fetchHistory(limit = 100) {
  try {
    const res = await fetch(`${BASE_URL}/api/history?limit=${limit}`);
    if (!res.ok) throw new Error(`HTTP error ${res.status}`);
    return await res.json();
  } catch (err) {
    console.error("fetchHistory error:", err);
    return null;
  }
}

export async function fetchModelMetrics() {
  try {
    const res = await fetch(`${BASE_URL}/api/model/metrics`);
    if (!res.ok) throw new Error(`HTTP error ${res.status}`);
    return await res.json();
  } catch (err) {
    console.error("fetchModelMetrics error:", err);
    return null;
  }
}
