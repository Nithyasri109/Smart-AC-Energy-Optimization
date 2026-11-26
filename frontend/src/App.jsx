import React, { useState, useEffect } from 'react';
import { LayoutDashboard, History, Cpu } from 'lucide-react';
import StatusHeader from './components/StatusHeader';
import Dashboard from './pages/Dashboard';
import HistoryPage from './pages/HistoryPage';
import ModelPerformancePage from './pages/ModelPerformancePage';
import { fetchLatestSensor, fetchHistory } from './services/api';
import './App.css';

export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [latestData, setLatestData] = useState(null);
  const [historyData, setHistoryData] = useState([]);
  const [lastUpdated, setLastUpdated] = useState(null);
  const [systemStatus, setSystemStatus] = useState({
    backend: 'online',
    model_loaded: true,
    database: 'connected'
  });

  const refreshTelemetry = async () => {
    try {
      const latest = await fetchLatestSensor();
      if (latest && latest.sensor_data) {
        setLatestData(latest);
        setSystemStatus({ backend: 'online', model_loaded: true, database: 'connected' });
      } else {
        setSystemStatus({ backend: 'offline', model_loaded: false, database: 'disconnected' });
      }

      const history = await fetchHistory(50);
      if (history && history.records) {
        setHistoryData(history.records);
      }
      setLastUpdated(new Date());
    } catch (err) {
      console.error("Telemetry refresh error:", err);
      setSystemStatus({ backend: 'offline', model_loaded: false, database: 'disconnected' });
    }
  };

  useEffect(() => {
    refreshTelemetry();
    // Auto refresh live data every 4 seconds
    const interval = setInterval(refreshTelemetry, 4000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="app-container">
      {/* Top System Status Header */}
      <StatusHeader
        systemStatus={systemStatus}
        onRefresh={refreshTelemetry}
        lastUpdated={lastUpdated}
      />

      {/* Navigation Tab Bar */}
      <nav style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
        <div className="nav-tabs">
          <button
            className={`tab-btn ${activeTab === 'dashboard' ? 'active' : ''}`}
            onClick={() => setActiveTab('dashboard')}
          >
            <LayoutDashboard size={18} />
            Dashboard
          </button>

          <button
            className={`tab-btn ${activeTab === 'history' ? 'active' : ''}`}
            onClick={() => setActiveTab('history')}
          >
            <History size={18} />
            Energy History
          </button>

          <button
            className={`tab-btn ${activeTab === 'model' ? 'active' : ''}`}
            onClick={() => setActiveTab('model')}
          >
            <Cpu size={18} />
            DNN Model Performance
          </button>
        </div>

        <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
          {lastUpdated ? `Last Sync: ${lastUpdated.toLocaleTimeString()}` : 'Syncing telemetry...'}
        </div>
      </nav>

      {/* Main Content Area */}
      <main style={{ minHeight: '600px' }}>
        {activeTab === 'dashboard' && (
          <Dashboard
            latestData={latestData}
            historyData={historyData}
            onRefresh={refreshTelemetry}
          />
        )}

        {activeTab === 'history' && <HistoryPage />}

        {activeTab === 'model' && <ModelPerformancePage />}
      </main>

      {/* Footer */}
      <footer style={{
        textAlign: 'center',
        padding: '1.5rem 0',
        marginTop: '2rem',
        borderTop: '1px solid var(--border-color)',
        color: 'var(--text-muted)',
        fontSize: '0.8rem'
      }}>
        <p>Smart Air-Conditioner Energy Optimization using IoT and Deep Neural Network (DNN)</p>
        <p style={{ fontSize: '0.75rem', marginTop: '0.25rem', color: 'var(--text-dim)' }}>
          Academic Project Demonstration Architecture • FastAPI • Keras DNN • SQLite • React + Vite
        </p>
      </footer>
    </div>
  );
}
