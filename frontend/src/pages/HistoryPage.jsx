import React, { useState, useEffect } from 'react';
import { Download, Filter, Search } from 'lucide-react';
import { fetchHistory } from '../services/api';

export default function HistoryPage() {
  const [historyRecords, setHistoryRecords] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');

  const loadHistory = async () => {
    setLoading(true);
    const data = await fetchHistory(200);
    if (data && data.records) {
      setHistoryRecords(data.records);
    }
    setLoading(false);
  };

  useEffect(() => {
    loadHistory();
  }, []);

  const exportCSV = () => {
    if (!historyRecords.length) return;

    const headers = [
      'Timestamp', 'Source', 'Room Temp (°C)', 'Room Humidity (%)', 'Occupancy',
      'AC Setpoint (°C)', 'Power Draw (kW)', 'Predicted Energy (kWh)',
      'Recommended Setpoint (°C)', 'Estimated Saving (%)'
    ];

    const rows = historyRecords.map((r) => [
      r.timestamp,
      r.source,
      r.sensor_data?.room_temperature,
      r.sensor_data?.room_humidity,
      r.sensor_data?.occupancy,
      r.sensor_data?.ac_setpoint,
      r.sensor_data?.power_consumption,
      r.prediction?.predicted_energy_kwh,
      r.recommendation?.recommended_setpoint,
      r.recommendation?.estimated_saving_percent
    ]);

    const csvContent = "data:text/csv;charset=utf-8," +
      [headers.join(','), ...rows.map(e => e.join(','))].join('\n');

    const encodedUri = encodeURI(csvContent);
    const link = document.createElement('a');
    link.setAttribute('href', encodedUri);
    link.setAttribute('download', `ac_energy_history_today.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const filtered = historyRecords.filter((r) => {
    if (!searchTerm) return true;
    const term = searchTerm.toLowerCase();
    return (
      r.timestamp?.toLowerCase().includes(term) ||
      r.source?.toLowerCase().includes(term) ||
      String(r.sensor_data?.room_temperature).includes(term)
    );
  });

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
        <div>
          <h2 style={{ fontSize: '1.25rem', color: 'var(--text-main)' }}>Telemetry & Energy Prediction History</h2>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>
            Live records of IoT sensor readings, DNN model inferences, and setpoint optimization advice
          </p>
        </div>

        <button className="btn-secondary" onClick={exportCSV}>
          <Download size={14} />
          <span>Export CSV</span>
        </button>
      </div>

      {/* Search Bar */}
      <div className="glass-card" style={{ padding: '0.85rem 1.25rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--text-muted)', fontSize: '0.85rem' }}>
          <Filter size={16} />
          <span>Showing Live Today Telemetry Logs ({filtered.length} entries)</span>
        </div>

        <div style={{ position: 'relative', minWidth: '240px' }}>
          <Search size={14} color="var(--text-muted)" style={{ position: 'absolute', left: '10px', top: '50%', transform: 'translateY(-50%)' }} />
          <input
            type="text"
            placeholder="Search records..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            style={{
              width: '100%',
              background: 'var(--bg-main)',
              border: '1px solid var(--border-color-dark)',
              color: 'var(--text-main)',
              padding: '0.4rem 0.75rem 0.4rem 2rem',
              borderRadius: 'var(--radius-sm)',
              outline: 'none',
              fontSize: '0.85rem'
            }}
          />
        </div>
      </div>

      {/* Table */}
      <div className="glass-card" style={{ padding: '0' }}>
        {loading ? (
          <div style={{ textAlign: 'center', padding: '2.5rem', color: 'var(--text-muted)', fontSize: '0.85rem' }}>
            Loading history records...
          </div>
        ) : filtered.length === 0 ? (
          <div style={{ textAlign: 'center', padding: '2.5rem', color: 'var(--text-muted)', fontSize: '0.85rem' }}>
            No live telemetry records stored yet today.
          </div>
        ) : (
          <div className="table-container">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Timestamp</th>
                  <th>Source</th>
                  <th>Room Temp</th>
                  <th>Humidity</th>
                  <th>Occupancy</th>
                  <th>Current Setpoint</th>
                  <th>Power (kW)</th>
                  <th>Predicted Energy</th>
                  <th>Recommended Setpoint</th>
                  <th>Est. Saving</th>
                </tr>
              </thead>
              <tbody>
                {filtered.map((r) => {
                  const tStr = r.timestamp ? new Date(r.timestamp).toLocaleString() : 'N/A';
                  const s = r.sensor_data || {};
                  const p = r.prediction || {};
                  const rec = r.recommendation || {};
                  
                  return (
                    <tr key={r.id}>
                      <td style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>{tStr}</td>
                      <td>
                        <span style={{
                          padding: '0.1rem 0.4rem',
                          borderRadius: 'var(--radius-sm)',
                          fontSize: '0.7rem',
                          fontWeight: '600',
                          background: r.source === 'esp32' ? '#f0fdf4' : '#eff6ff',
                          color: r.source === 'esp32' ? '#15803d' : '#1d4ed8',
                          border: `1px solid ${r.source === 'esp32' ? '#bbf7d0' : '#bfdbfe'}`
                        }}>
                          {r.source.toUpperCase()}
                        </span>
                      </td>
                      <td>{s.room_temperature}°C</td>
                      <td>{s.room_humidity}%</td>
                      <td>{s.occupancy}</td>
                      <td style={{ color: 'var(--accent-amber)', fontWeight: '600' }}>{s.ac_setpoint}°C</td>
                      <td>{s.power_consumption} kW</td>
                      <td style={{ color: 'var(--text-main)', fontWeight: '600' }}>{p.predicted_energy_kwh} kWh</td>
                      <td style={{ color: 'var(--primary-dark)', fontWeight: '600' }}>{rec.recommended_setpoint}°C</td>
                      <td style={{ color: rec.estimated_saving_percent > 0 ? 'var(--accent-green)' : 'var(--text-muted)' }}>
                        {rec.estimated_saving_percent ? `~${rec.estimated_saving_percent}%` : '0%'}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}

