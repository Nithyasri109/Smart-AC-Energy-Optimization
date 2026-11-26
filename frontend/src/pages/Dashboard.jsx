import React from 'react';
import { Thermometer, Droplets, Users, Sliders, Zap } from 'lucide-react';
import SensorCard from '../components/SensorCard';
import PredictionCard from '../components/PredictionCard';
import RecommendationCard from '../components/RecommendationCard';
import RealtimeCharts from '../components/RealtimeCharts';

export default function Dashboard({ latestData, historyData, onRefresh }) {
  const sensor = latestData?.sensor_data || {};
  const prediction = latestData?.prediction;
  const recommendation = latestData?.recommendation;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      {/* Live Sensor Cards Grid */}
      <section className="sensor-cards-grid">
        <SensorCard
          title="Room Temperature"
          value={sensor.room_temperature}
          unit="°C"
          icon={Thermometer}
          type="temp"
          subtext={`Outside: ${sensor.outside_temperature !== undefined ? sensor.outside_temperature : '--'}°C`}
        />

        <SensorCard
          title="Room Humidity"
          value={sensor.room_humidity}
          unit="%"
          icon={Droplets}
          type="humidity"
          subtext={`Outside: ${sensor.outside_humidity !== undefined ? sensor.outside_humidity : '--'}%`}
        />

        <SensorCard
          title="Occupancy"
          value={sensor.occupancy}
          unit="people"
          icon={Users}
          type="occupancy"
          subtext="Detected indoor count"
        />

        <SensorCard
          title="AC Setpoint"
          value={sensor.ac_setpoint}
          unit="°C"
          icon={Sliders}
          type="setpoint"
          subtext={`Mode: ${sensor.ac_mode === 0 ? 'Cool' : 'Auto'}`}
        />

        <SensorCard
          title="AC Power Draw"
          value={sensor.power_consumption}
          unit="kW"
          icon={Zap}
          type="power"
          subtext={`Runtime: ${sensor.ac_runtime || 0} mins`}
        />
      </section>

      {/* DNN Prediction & Optimization Recommendation Cards */}
      <section className="ai-section-grid">
        <PredictionCard prediction={prediction} />
        <RecommendationCard recommendation={recommendation} onApplied={onRefresh} />
      </section>

      {/* Real-time Charts Section */}
      <section style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h3 style={{ fontSize: '1.1rem', color: 'var(--text-main)' }}>Live Telemetry & Energy Analytics</h3>
          <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Synchronized every 4 seconds</span>
        </div>
        <RealtimeCharts historyData={historyData} />
      </section>
    </div>
  );
}

