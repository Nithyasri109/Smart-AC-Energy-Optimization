import React from 'react';

export default function SensorCard({ title, value, unit, icon: Icon, type, subtext }) {
  return (
    <div className={`glass-card sensor-card ${type}`}>
      <div className="card-header-row">
        <span>{title}</span>
        {Icon && <Icon size={16} color="var(--text-muted)" />}
      </div>
      
      <div className="card-value">
        {value !== undefined && value !== null ? value : '--'}
        <span style={{ fontSize: '1rem', fontWeight: '500', marginLeft: '4px', color: 'var(--text-muted)' }}>
          {unit}
        </span>
      </div>
      
      {subtext && <div className="card-subtext">{subtext}</div>}
    </div>
  );
}

