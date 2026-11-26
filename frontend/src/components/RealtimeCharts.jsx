import React from 'react';
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend, AreaChart, Area
} from 'recharts';

export default function RealtimeCharts({ historyData }) {
  if (!historyData || historyData.length === 0) {
    return (
      <div className="glass-card" style={{ textAlign: 'center', padding: '2.5rem' }}>
        <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem' }}>Waiting for IoT sensor telemetry history...</p>
      </div>
    );
  }

  // Format data array chronologically (oldest to newest for charting)
  const chartData = [...historyData].reverse().map((item) => {
    const timeStr = item.timestamp ? new Date(item.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' }) : '';
    return {
      time: timeStr,
      roomTemp: item.sensor_data?.room_temperature,
      outsideTemp: item.sensor_data?.outside_temperature,
      roomHumidity: item.sensor_data?.room_humidity,
      powerKw: item.sensor_data?.power_consumption,
      setpoint: item.sensor_data?.ac_setpoint,
      recSetpoint: item.recommendation?.recommended_setpoint,
      predEnergy: item.prediction?.predicted_energy_kwh
    };
  });

  return (
    <div className="charts-grid">
      {/* Chart 1: Temperature & Humidity vs Time */}
      <div className="glass-card chart-card">
        <div className="chart-header">
          <h4 style={{ fontSize: '0.95rem', color: 'var(--text-main)' }}>Indoor / Outdoor Climate Telemetry</h4>
          <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>°C and %</span>
        </div>
        <div className="chart-container">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
              <CartesianGrid strokeDasharray="2 2" stroke="#e2e8f0" />
              <XAxis dataKey="time" stroke="#64748b" tick={{ fontSize: 10 }} />
              <YAxis stroke="#64748b" tick={{ fontSize: 10 }} />
              <Tooltip
                contentStyle={{ background: '#ffffff', borderColor: '#cbd5e1', borderRadius: '4px', fontSize: '12px', color: '#0f172a', boxShadow: '0 2px 4px rgba(0,0,0,0.05)' }}
              />
              <Legend wrapperStyle={{ fontSize: '11px', color: '#64748b' }} />
              <Line type="monotone" dataKey="roomTemp" name="Room Temp (°C)" stroke="#d97706" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="outsideTemp" name="Outside Temp (°C)" stroke="#dc2626" strokeWidth={1.5} strokeDasharray="3 3" dot={false} />
              <Line type="monotone" dataKey="roomHumidity" name="Humidity (%)" stroke="#2563eb" strokeWidth={1.5} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Chart 2: Power Consumption & DNN Energy Prediction */}
      <div className="glass-card chart-card">
        <div className="chart-header">
          <h4 style={{ fontSize: '0.95rem', color: 'var(--text-main)' }}>AC Power Draw & DNN Energy Prediction</h4>
          <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>kW / kWh</span>
        </div>
        <div className="chart-container">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
              <defs>
                <linearGradient id="powerGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#2563eb" stopOpacity={0.15}/>
                  <stop offset="95%" stopColor="#2563eb" stopOpacity={0.0}/>
                </linearGradient>
                <linearGradient id="predGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#0d9488" stopOpacity={0.2}/>
                  <stop offset="95%" stopColor="#0d9488" stopOpacity={0.0}/>
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="2 2" stroke="#e2e8f0" />
              <XAxis dataKey="time" stroke="#64748b" tick={{ fontSize: 10 }} />
              <YAxis stroke="#64748b" tick={{ fontSize: 10 }} />
              <Tooltip
                contentStyle={{ background: '#ffffff', borderColor: '#cbd5e1', borderRadius: '4px', fontSize: '12px', color: '#0f172a', boxShadow: '0 2px 4px rgba(0,0,0,0.05)' }}
              />
              <Legend wrapperStyle={{ fontSize: '11px', color: '#64748b' }} />
              <Area type="monotone" dataKey="powerKw" name="AC Power (kW)" stroke="#2563eb" fillOpacity={1} fill="url(#powerGrad)" strokeWidth={1.5} />
              <Area type="monotone" dataKey="predEnergy" name="DNN Predicted (kWh)" stroke="#0d9488" fillOpacity={1} fill="url(#predGrad)" strokeWidth={2} />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Chart 3: Setpoint Comparison */}
      <div className="glass-card chart-card" style={{ gridColumn: '1 / -1' }}>
        <div className="chart-header">
          <h4 style={{ fontSize: '0.95rem', color: 'var(--text-main)' }}>Active Setpoint vs Recommended Setpoint Trajectory</h4>
          <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>°C target</span>
        </div>
        <div className="chart-container" style={{ height: '210px' }}>
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
              <CartesianGrid strokeDasharray="2 2" stroke="#e2e8f0" />
              <XAxis dataKey="time" stroke="#64748b" tick={{ fontSize: 10 }} />
              <YAxis domain={[18, 28]} stroke="#64748b" tick={{ fontSize: 10 }} />
              <Tooltip
                contentStyle={{ background: '#ffffff', borderColor: '#cbd5e1', borderRadius: '4px', fontSize: '12px', color: '#0f172a', boxShadow: '0 2px 4px rgba(0,0,0,0.05)' }}
              />
              <Legend wrapperStyle={{ fontSize: '11px', color: '#64748b' }} />
              <Line type="stepAfter" dataKey="setpoint" name="Active AC Setpoint (°C)" stroke="#d97706" strokeWidth={2} dot={{ r: 2 }} />
              <Line type="stepAfter" dataKey="recSetpoint" name="Recommended Setpoint (°C)" stroke="#0d9488" strokeWidth={2} strokeDasharray="3 3" dot={{ r: 2 }} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}

