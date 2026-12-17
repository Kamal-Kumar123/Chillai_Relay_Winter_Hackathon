import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Snowflake, Thermometer, Wind, AlertTriangle, RefreshCw } from 'lucide-react';
import { useWeather, useSimulateWeather, useRefreshWeather } from '../hooks/useApi';
import LoadingSpinner from '../components/common/LoadingSpinner';
import { riskColor, formatDate } from '../lib/utils';

const LOCATIONS = ['srinagar', 'gulmarg', 'pahalgam', 'anantnag', 'baramulla'];

/** Air temperature level (LOW = cold). Not the same wording as ops "risk". */
function temperatureLevel(minTemp: unknown): { label: string; className: string } {
  const t = Number(minTemp);
  if (!Number.isFinite(t)) return { label: 'N/A', className: 'text-gray-400' };
  if (t < -15) return { label: 'VERY LOW', className: 'text-critical' };
  if (t < -10) return { label: 'LOW', className: 'text-orange-500' };
  if (t < -5) return { label: 'COOL', className: 'text-warning' };
  if (t < 5) return { label: 'CHILLY', className: 'text-glacier' };
  return { label: 'MILD', className: 'text-success' };
}

export default function Weather() {
  const [location, setLocation] = useState('srinagar');
  const { data: weather, isLoading, isFetching } = useWeather(location);
  const simulateMutation = useSimulateWeather();
  const refreshMutation = useRefreshWeather();

  const handleSimulate = async (scenario: string) => {
    try {
      await simulateMutation.mutateAsync({ location_id: location, scenario });
    } catch (err: any) {
      alert(err.message);
    }
  };

  const handleRefresh = async () => {
    try {
      await refreshMutation.mutateAsync();
    } catch (err: any) {
      alert(err.message || 'Refresh failed');
    }
  };

  if (isLoading) return <LoadingSpinner />;

  const risk: any = weather?.risk_indicators || {};
  const forecast = weather?.forecast?.slice(0, 24) || [];
  const overall = String(risk.overall_risk || 'n/a').toLowerCase();
  const isLive = weather?.mode === 'live' || weather?.source === 'open_meteo';
  const tempUi = temperatureLevel(risk.min_temperature);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between gap-3 flex-wrap">
        <div>
          <h1 className="text-2xl font-bold">Weather Intelligence</h1>
          <p className="text-sm text-gray-400 mt-1">
            Live Open-Meteo risk for Srinagar, Gulmarg and other Kashmir locations
          </p>
        </div>
        <div className="flex gap-2 items-center flex-wrap">
          <select className="input-field w-auto" value={location} onChange={(e) => setLocation(e.target.value)}>
            {LOCATIONS.map((l) => (
              <option key={l} value={l}>
                {l.charAt(0).toUpperCase() + l.slice(1)}
              </option>
            ))}
          </select>
          <button
            className="btn-secondary text-sm inline-flex items-center gap-2"
            onClick={handleRefresh}
            disabled={refreshMutation.isPending || isFetching}
          >
            <RefreshCw className={`w-3.5 h-3.5 ${refreshMutation.isPending || isFetching ? 'animate-spin' : ''}`} />
            {refreshMutation.isPending ? 'Refreshing…' : 'Refresh live'}
          </button>
        </div>
      </div>

      <div className="flex items-center gap-2 flex-wrap text-xs">
        <span className={`badge ${isLive ? 'badge-success' : 'badge-warning'}`}>
          {isLive ? 'LIVE Open-Meteo' : `Mode: ${weather?.mode || weather?.source || 'unknown'}`}
        </span>
        <span className={`badge ${overall === 'high' || overall === 'severe' ? 'badge-critical' : overall === 'moderate' ? 'badge-warning' : 'badge-success'}`}>
          Overall: {String(risk.overall_risk || 'N/A').toUpperCase()}
        </span>
        <span className="text-gray-500">Fetched: {formatDate(weather?.fetched_at || '')}</span>
      </div>

      {(overall === 'high' || overall === 'severe') && (
        <div className="rounded-lg border border-critical/40 bg-critical/10 px-4 py-3 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
          <p className="text-sm text-gray-200">
            Risk is <strong className="uppercase">{overall}</strong> — open Replanning to generate a
            proposal, cancel at-risk assignments, and release stock.
          </p>
          <Link to="/replanning" className="btn-danger text-sm shrink-0 text-center">
            Open Replanning →
          </Link>
        </div>
      )}

      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="card text-center">
          <AlertTriangle className={`w-8 h-8 mx-auto mb-2 ${riskColor(risk.overall_risk || 'low')}`} />
          <p className={`text-lg font-bold uppercase ${riskColor(risk.overall_risk || 'low')}`}>
            {risk.overall_risk || 'N/A'}
          </p>
          <p className="text-xs text-gray-400">Overall Risk</p>
        </div>
        <div className="card text-center">
          <Snowflake className={`w-8 h-8 mx-auto mb-2 ${riskColor(risk.snowfall_risk || 'low')}`} />
          <p className={`text-lg font-bold uppercase ${riskColor(risk.snowfall_risk || 'low')}`}>
            {risk.snowfall_risk || 'N/A'}
          </p>
          <p className="text-xs text-gray-400">Snowfall</p>
        </div>
        <div className="card text-center">
          <Thermometer className={`w-8 h-8 mx-auto mb-2 ${tempUi.className}`} />
          <p className={`text-lg font-bold uppercase ${tempUi.className}`}>{tempUi.label}</p>
          <p className="text-xs text-gray-400">Temperature</p>
          {risk.min_temperature != null && (
            <p className="text-[11px] text-gray-500 mt-1">min {risk.min_temperature}°C</p>
          )}
        </div>
        <div className="card text-center">
          <Wind className={`w-8 h-8 mx-auto mb-2 ${riskColor(risk.wind_risk || 'low')}`} />
          <p className={`text-lg font-bold uppercase ${riskColor(risk.wind_risk || 'low')}`}>
            {risk.wind_risk || 'N/A'}
          </p>
          <p className="text-xs text-gray-400">Wind</p>
        </div>
      </div>

      <div className="card">
        <h3 className="font-semibold mb-3">Simulation Controls (Demo Only)</h3>
        <p className="text-sm text-gray-400 mb-3">
          Demo-only artificial scenarios. Normal data is live Open-Meteo — use Refresh live to restore.
        </p>
        <div className="flex gap-3 flex-wrap">
          <button className="btn-secondary text-sm" onClick={() => handleSimulate('normal')} disabled={simulateMutation.isPending}>
            Normal Weather
          </button>
          <button
            className="btn-danger text-sm"
            onClick={async () => {
              await handleSimulate('severe_snowfall');
            }}
            disabled={simulateMutation.isPending}
          >
            Severe Snowfall
          </button>
          <Link to="/replanning" className="btn-secondary text-sm inline-flex items-center">
            Then open Replanning →
          </Link>
        </div>
      </div>

      {forecast.length > 0 && (
        <div className="card overflow-x-auto">
          <h3 className="font-semibold mb-3">Hourly Forecast — {location.charAt(0).toUpperCase() + location.slice(1)}</h3>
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
                  <td
                    className={`py-2 px-3 text-right ${
                      h.temperature_2m < -10 ? 'text-critical' : h.temperature_2m < 0 ? 'text-warning' : 'text-success'
                    }`}
                  >
                    {h.temperature_2m}
                  </td>
                  <td className="py-2 px-3 text-right text-gray-400">{h.apparent_temperature}</td>
                  <td className={`py-2 px-3 text-right ${h.snowfall > 2 ? 'text-critical font-bold' : 'text-gray-400'}`}>
                    {h.snowfall}
                  </td>
                  <td className="py-2 px-3 text-right text-gray-400">{h.precipitation_probability}%</td>
                  <td className={`py-2 px-3 text-right ${h.wind_speed_10m > 30 ? 'text-warning' : 'text-gray-400'}`}>
                    {h.wind_speed_10m}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
