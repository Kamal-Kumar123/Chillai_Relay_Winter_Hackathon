import { useState } from 'react';
import { Cloud, Snowflake, Thermometer, Wind, AlertTriangle } from 'lucide-react';
import { useWeather, useSimulateWeather } from '../hooks/useApi';
import LoadingSpinner from '../components/common/LoadingSpinner';
import { riskColor, formatDate } from '../lib/utils';

const LOCATIONS = ['srinagar', 'gulmarg', 'pahalgam', 'anantnag', 'baramulla'];

export default function Weather() {
  const [location, setLocation] = useState('srinagar');
  const { data: weather, isLoading } = useWeather(location);
  const simulateMutation = useSimulateWeather();

  const handleSimulate = async (scenario: string) => {
    try {
      await simulateMutation.mutateAsync({ location_id: location, scenario });
      window.location.reload();
    } catch (err: any) {
      alert(err.message);
    }
  };

  if (isLoading) return <LoadingSpinner />;

  const risk: any = weather?.risk_indicators || {};
  const forecast = weather?.forecast?.slice(0, 24) || [];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Weather Intelligence</h1>
          <p className="text-sm text-gray-400 mt-1">Monitor weather conditions across Kashmir</p>
        </div>
        <div className="flex gap-2">
          <select className="input-field w-auto" value={location} onChange={(e) => setLocation(e.target.value)}>
            {LOCATIONS.map(l => <option key={l} value={l}>{l.charAt(0).toUpperCase() + l.slice(1)}</option>)}
          </select>
        </div>
      </div>

      {/* Risk Summary */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="card text-center">
          <AlertTriangle className={`w-8 h-8 mx-auto mb-2 ${riskColor(risk.overall_risk || 'low')}`} />
          <p className={`text-lg font-bold uppercase ${riskColor(risk.overall_risk || 'low')}`}>{risk.overall_risk || 'N/A'}</p>
          <p className="text-xs text-gray-400">Overall Risk</p>
        </div>
        <div className="card text-center">
          <Snowflake className={`w-8 h-8 mx-auto mb-2 ${riskColor(risk.snowfall_risk || 'low')}`} />
          <p className={`text-lg font-bold ${riskColor(risk.snowfall_risk || 'low')}`}>{risk.snowfall_risk || 'N/A'}</p>
          <p className="text-xs text-gray-400">Snowfall</p>
        </div>
        <div className="card text-center">
          <Thermometer className={`w-8 h-8 mx-auto mb-2 ${riskColor(risk.temperature_risk || 'low')}`} />
          <p className={`text-lg font-bold ${riskColor(risk.temperature_risk || 'low')}`}>{risk.temperature_risk || 'N/A'}</p>
          <p className="text-xs text-gray-400">Temperature</p>
        </div>
        <div className="card text-center">
          <Wind className={`w-8 h-8 mx-auto mb-2 ${riskColor(risk.wind_risk || 'low')}`} />
          <p className={`text-lg font-bold ${riskColor(risk.wind_risk || 'low')}`}>{risk.wind_risk || 'N/A'}</p>
          <p className="text-xs text-gray-400">Wind</p>
        </div>
      </div>

      {/* Simulation Controls */}
      <div className="card">
        <h3 className="font-semibold mb-3">🧪 Simulation Controls (Demo Only)</h3>
        <p className="text-sm text-gray-400 mb-3">Simulate weather scenarios for testing replanning.</p>
        <div className="flex gap-3">
          <button className="btn-secondary text-sm" onClick={() => handleSimulate('normal')}>Normal Weather</button>
          <button className="btn-danger text-sm" onClick={() => handleSimulate('severe_snowfall')}>⛈️ Severe Snowfall</button>
        </div>
        <p className="text-xs text-gray-500 mt-2">Source: {weather?.source} | Mode: {weather?.mode} | Fetched: {formatDate(weather?.fetched_at || '')}</p>
      </div>

      {/* Forecast Table */}
      {forecast.length > 0 && (
        <div className="card overflow-x-auto">
          <h3 className="font-semibold mb-3">Hourly Forecast</h3>
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-700">
                <th className="text-left py-2 px-3 text-gray-400">Time</th>
                <th className="text-right py-2 px-3 text-gray-400">Temp °C</th>
                <th className="text-right py-2 px-3 text-gray-400">Feels Like</th>
                <th className="text-right py-2 px-3 text-gray-400">Snow cm</th>
                <th className="text-right py-2 px-3 text-gray-400">Precip %</th>
                <th className="text-right py-2 px-3 text-gray-400">Wind km/h</th>
              </tr>
            </thead>
            <tbody>
              {forecast.map((h: any, i: number) => (
                <tr key={i} className="border-b border-gray-800">
                  <td className="py-2 px-3 text-xs">{h.time?.split('T')[1]?.slice(0, 5) || h.time}</td>
                  <td className={`py-2 px-3 text-right ${h.temperature_2m < -10 ? 'text-critical' : h.temperature_2m < 0 ? 'text-warning' : 'text-success'}`}>{h.temperature_2m}</td>
                  <td className="py-2 px-3 text-right text-gray-400">{h.apparent_temperature}</td>
                  <td className={`py-2 px-3 text-right ${h.snowfall > 2 ? 'text-critical font-bold' : 'text-gray-400'}`}>{h.snowfall}</td>
                  <td className="py-2 px-3 text-right text-gray-400">{h.precipitation_probability}%</td>
                  <td className={`py-2 px-3 text-right ${h.wind_speed_10m > 30 ? 'text-warning' : 'text-gray-400'}`}>{h.wind_speed_10m}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
