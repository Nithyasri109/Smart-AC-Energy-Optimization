import React, { useState, useEffect } from 'react';
import { Cpu, Award, BarChart2, Layers, AlertCircle } from 'lucide-react';
import { fetchModelMetrics } from '../services/api';

export default function ModelPerformancePage() {
  const [modelData, setModelData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    async function loadMetrics() {
      setLoading(true);
      const res = await fetchModelMetrics();
      if (res && res.metrics) {
        setModelData(res);
      } else {
        setError("Could not load model metrics. Ensure ml/train_model.py has completed.");
      }
      setLoading(false);
    }
    loadMetrics();
  }, []);

  const metrics = modelData?.metrics || {};

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      <div>
        <h2 style={{ fontSize: '1.25rem', display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--text-main)' }}>
          <Cpu size={22} color="var(--primary)" />
          Deep Neural Network (DNN) Model Metrics & Architecture
        </h2>
        <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>
          Evaluation results generated from the trained TensorFlow/Keras regression model
        </p>
      </div>

      {loading ? (
        <div className="glass-card" style={{ textAlign: 'center', padding: '2.5rem' }}>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>Loading DNN metrics & evaluation plots...</p>
        </div>
      ) : error ? (
        <div className="glass-card" style={{ borderColor: 'var(--accent-rose)', padding: '1.5rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--accent-rose)', fontSize: '0.9rem' }}>
            <AlertCircle size={18} />
            <span>{error}</span>
          </div>
        </div>
      ) : (
        <>
          {/* Architecture Visualizer - Academic Sequential Flow */}
          <div className="glass-card">
            <h3 style={{ fontSize: '0.95rem', marginBottom: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
              <Layers size={18} color="var(--primary)" />
              Model Architecture Blueprint
            </h3>

            <div className="arch-flow">
              <div className="arch-node">
                <div className="title">Input Features</div>
                <div className="units">13</div>
                <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Telemetry Data</div>
              </div>

              <div className="arch-arrow">➔</div>

              <div className="arch-node">
                <div className="title">Dense Layer 1</div>
                <div className="units" style={{ color: 'var(--accent-blue)' }}>64</div>
                <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>ReLU Activation</div>
              </div>

              <div className="arch-arrow">➔</div>

              <div className="arch-node">
                <div className="title">Dense Layer 2</div>
                <div className="units" style={{ color: 'var(--primary)' }}>32</div>
                <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>ReLU Activation</div>
              </div>

              <div className="arch-arrow">➔</div>

              <div className="arch-node">
                <div className="title">Dense Layer 3</div>
                <div className="units" style={{ color: 'var(--accent-amber)' }}>16</div>
                <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>ReLU Activation</div>
              </div>

              <div className="arch-arrow">➔</div>

              <div className="arch-node">
                <div className="title">Output Layer</div>
                <div className="units" style={{ color: 'var(--accent-green)' }}>1</div>
                <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Energy (kWh)</div>
              </div>
            </div>
          </div>

          {/* Academic Metric Badges */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem' }}>
            <div className="glass-card" style={{ borderLeft: '3px solid var(--accent-blue)' }}>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>R-Squared Score ($R^2$)</div>
              <div style={{ fontSize: '1.75rem', fontWeight: '700', color: 'var(--text-main)', fontFamily: 'var(--font-heading)' }}>
                {metrics.r2 !== undefined ? metrics.r2.toFixed(4) : '--'}
              </div>
              <div style={{ fontSize: '0.75rem', color: 'var(--accent-green)' }}>Variance Explained ({metrics.r2 ? (metrics.r2 * 100).toFixed(2) : 0}%)</div>
            </div>

            <div className="glass-card" style={{ borderLeft: '3px solid var(--primary)' }}>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Mean Absolute Error (MAE)</div>
              <div style={{ fontSize: '1.75rem', fontWeight: '700', color: 'var(--text-main)', fontFamily: 'var(--font-heading)' }}>
                {metrics.mae !== undefined ? `${metrics.mae.toFixed(4)}` : '--'}
              </div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Average Error in kWh</div>
            </div>

            <div className="glass-card" style={{ borderLeft: '3px solid var(--accent-amber)' }}>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Root Mean Sq Error (RMSE)</div>
              <div style={{ fontSize: '1.75rem', fontWeight: '700', color: 'var(--text-main)', fontFamily: 'var(--font-heading)' }}>
                {metrics.rmse !== undefined ? `${metrics.rmse.toFixed(4)}` : '--'}
              </div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Standard Deviation of Residuals</div>
            </div>

            <div className="glass-card" style={{ borderLeft: '3px solid var(--text-muted)' }}>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Mean Squared Error (MSE)</div>
              <div style={{ fontSize: '1.75rem', fontWeight: '700', color: 'var(--text-main)', fontFamily: 'var(--font-heading)' }}>
                {metrics.mse !== undefined ? metrics.mse.toFixed(4) : '--'}
              </div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Loss Function Metric</div>
            </div>
          </div>

          {/* Generated Plots */}
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.25rem' }}>
            <div className="glass-card">
              <h4 style={{ marginBottom: '0.75rem', fontSize: '0.9rem', color: 'var(--text-main)', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                <BarChart2 size={16} color="var(--primary)" />
                Figure 1: Training & Validation Loss Curve
              </h4>
              <img
                src="/api/model/plots/training_loss"
                alt="DNN Training Loss Plot"
                style={{ width: '100%', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-color)' }}
                onError={(e) => { e.target.style.display = 'none'; }}
              />
            </div>

            <div className="glass-card">
              <h4 style={{ marginBottom: '0.75rem', fontSize: '0.9rem', color: 'var(--text-main)', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                <Award size={16} color="var(--primary)" />
                Figure 2: Actual vs Predicted Energy Regression
              </h4>
              <img
                src="/api/model/plots/actual_vs_predicted"
                alt="Actual vs Predicted Plot"
                style={{ width: '100%', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-color)' }}
                onError={(e) => { e.target.style.display = 'none'; }}
              />
            </div>
          </div>
        </>
      )}
    </div>
  );
}

