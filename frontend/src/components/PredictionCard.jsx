import React from 'react';
import { Cpu, Activity, Clock } from 'lucide-react';

export default function PredictionCard({ prediction }) {
  const predictedValue = prediction?.predicted_energy_kwh;
  const timestamp = prediction?.timestamp ? new Date(prediction.timestamp).toLocaleTimeString() : 'N/A';
  const status = prediction?.model_status || 'Active Keras DNN Model';

  return (
    <div className="glass-card prediction-card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid var(--border-color)', paddingBottom: '0.75rem' }}>
        <h3 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '1rem', color: 'var(--text-main)' }}>
          <Cpu size={18} color="var(--primary)" />
          DNN Energy Consumption Prediction
        </h3>
        <span style={{ fontSize: '0.75rem', background: 'var(--bg-subtle)', color: 'var(--text-muted)', border: '1px solid var(--border-color)', padding: '0.15rem 0.5rem', borderRadius: 'var(--radius-sm)' }}>
          Keras Regression Model
        </span>
      </div>

      <div className="prediction-value-badge">
        <span className="big-kwh">
          {predictedValue !== undefined ? predictedValue.toFixed(2) : '--.--'}
        </span>
        <span className="unit-kwh">kWh</span>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', fontSize: '0.85rem', color: 'var(--text-muted)' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
          <Clock size={14} color="var(--text-muted)" />
          <span>Prediction Timestamp: <strong style={{ color: 'var(--text-main)' }}>{timestamp}</strong></span>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
          <Activity size={14} color="var(--text-muted)" />
          <span>Model Status: <strong style={{ color: 'var(--accent-green)' }}>{status}</strong></span>
        </div>
      </div>
      
      <p style={{ marginTop: '0.75rem', fontSize: '0.75rem', color: 'var(--text-muted)', borderTop: '1px solid var(--border-color)', paddingTop: '0.5rem' }}>
        Inference computed dynamically from indoor/outdoor climate telemetry evaluated against trained Keras DNN weights.
      </p>
    </div>
  );
}

