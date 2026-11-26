import React from 'react';
import { Cpu, Database, RefreshCw, Zap } from 'lucide-react';

export default function StatusHeader({ systemStatus, onRefresh, lastUpdated }) {
  const isOnline = systemStatus.backend === 'online';
  const isDnnLoaded = systemStatus.model_loaded;
  const isDbConnected = systemStatus.database === 'connected';

  return (
    <header className="header-bar">
      <div className="brand-title">
        <Zap size={22} color="var(--primary)" />
        <div>
          <h1>Smart AC Energy Optimization</h1>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>
            IoT & DNN Based Climate and Energy Controller
          </p>
        </div>
        <span className="brand-badge">Academic Project</span>
      </div>

      <div className="status-pills">
        <div className="status-item">
          <span className={`pulse-dot ${isOnline ? '' : 'offline'}`}></span>
          <span>Backend: <strong>{isOnline ? 'Online' : 'Offline'}</strong></span>
        </div>

        <div className="status-item">
          <Cpu size={14} color={isDnnLoaded ? 'var(--accent-green)' : 'var(--accent-rose)'} />
          <span>DNN Model: <strong>{isDnnLoaded ? 'Loaded (Keras)' : 'Not Loaded'}</strong></span>
        </div>

        <div className="status-item">
          <Database size={14} color={isDbConnected ? 'var(--accent-green)' : 'var(--accent-rose)'} />
          <span>SQLite DB: <strong>{isDbConnected ? 'Connected' : 'Disconnected'}</strong></span>
        </div>

        <button className="btn-secondary" onClick={onRefresh} title="Manual Refresh">
          <RefreshCw size={14} />
          <span>Refresh</span>
        </button>
      </div>
    </header>
  );
}

