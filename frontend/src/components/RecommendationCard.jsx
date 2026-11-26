import React, { useState } from 'react';
import { Sliders, ArrowRight, CheckCircle2, TrendingDown } from 'lucide-react';
import { applyRecommendation } from '../services/api';

export default function RecommendationCard({ recommendation, onApplied }) {
  const [applying, setApplying] = useState(false);
  const [appliedMsg, setAppliedMsg] = useState('');

  if (!recommendation) {
    return (
      <div className="glass-card recommendation-card">
        <h3 style={{ fontSize: '1rem', color: 'var(--text-main)' }}>Setpoint Optimization Recommendation</h3>
        <p style={{ marginTop: '0.5rem', color: 'var(--text-muted)', fontSize: '0.85rem' }}>Analyzing telemetry...</p>
      </div>
    );
  }

  const {
    current_setpoint,
    recommended_setpoint,
    current_predicted_energy,
    recommended_predicted_energy,
    estimated_saving_kwh,
    estimated_saving_percent,
    recommendation_text
  } = recommendation;

  const handleApply = async () => {
    setApplying(true);
    setAppliedMsg('');
    const res = await applyRecommendation(recommended_setpoint);
    setApplying(false);
    if (res && res.status === 'success') {
      setAppliedMsg(`AC setpoint updated to ${recommended_setpoint}°C`);
      if (onApplied) onApplied(recommended_setpoint);
      setTimeout(() => setAppliedMsg(''), 4000);
    }
  };

  const hasSavings = estimated_saving_percent > 0 && current_setpoint !== recommended_setpoint;

  return (
    <div className="glass-card recommendation-card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid var(--border-color)', paddingBottom: '0.75rem' }}>
        <h3 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '1rem', color: 'var(--text-main)' }}>
          <Sliders size={18} color="var(--primary)" />
          Setpoint Optimization Recommendation
        </h3>

        {hasSavings && (
          <div className="saving-pill">
            <TrendingDown size={14} />
            <span>Save ~{estimated_saving_percent}% ({estimated_saving_kwh} kWh)</span>
          </div>
        )}
      </div>

      <div className="setpoint-comparison-row">
        <div className="sp-box">
          <div className="label">Current Setpoint</div>
          <div className="val" style={{ color: 'var(--accent-amber)' }}>{current_setpoint}°C</div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
            Pred: {current_predicted_energy?.toFixed(2)} kWh
          </div>
        </div>

        <ArrowRight size={20} color="var(--text-muted)" />

        <div className="sp-box">
          <div className="label">Recommended Setpoint</div>
          <div className="val" style={{ color: 'var(--primary-dark)' }}>{recommended_setpoint}°C</div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
            Pred: {recommended_predicted_energy?.toFixed(2)} kWh
          </div>
        </div>
      </div>

      <p style={{ fontSize: '0.85rem', color: 'var(--text-main)', lineHeight: '1.4', marginBottom: '1rem' }}>
        {recommendation_text}
      </p>

      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '0.75rem' }}>
        <button
          className="btn-primary"
          onClick={handleApply}
          disabled={applying || current_setpoint === recommended_setpoint}
        >
          <CheckCircle2 size={16} />
          {applying ? 'Applying...' : current_setpoint === recommended_setpoint ? 'Optimal Setpoint Active' : 'Apply Recommendation'}
        </button>

        {appliedMsg && (
          <span style={{ fontSize: '0.8rem', color: 'var(--accent-green)', fontWeight: '500' }}>
            ✓ {appliedMsg}
          </span>
        )}
      </div>
    </div>
  );
}

