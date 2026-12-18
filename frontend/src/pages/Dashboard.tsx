import { Package, FileText, Truck, Cloud, AlertTriangle, CheckCircle, TrendingUp, Layers } from 'lucide-react';
import { Link } from 'react-router-dom';
import StatCard from '../components/common/StatCard';
import LoadingSpinner from '../components/common/LoadingSpinner';
import ErrorMessage from '../components/common/ErrorMessage';
import { useAnalyticsOverview, useAssignments, useRequests, useWeather } from '../hooks/useApi';
import { useAuthStore } from '../stores/authStore';

export default function Dashboard() {
  const { user } = useAuthStore();
  const { data: overview, isLoading, error } = useAnalyticsOverview();
  const { data: requests } = useRequests();
  const { data: assignments } = useAssignments();
  const { data: weather } = useWeather('srinagar');

  if (isLoading) return <LoadingSpinner />;
  if (error) return <ErrorMessage error={error as Error} />;

  const o = overview || ({} as any);
  const risk = weather?.risk_indicators?.overall_risk || 'unknown';
  // Collection centre dashboard = own org stock only (not other accounts' donations)
  const isCentre = user?.role === 'collection_centre';
  const requestItems = isCentre ? [] : requests?.items || [];
  const assignmentItems = isCentre ? [] : assignments?.items || [];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Welcome, {user?.display_name}</h1>
        <p className="text-gray-400 text-sm mt-1">
          Chillai Relay Operations Dashboard — live stock, requests, deliveries & weather risk
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard title="Available Resources" value={o.available_resources || 0} icon={Package} color="text-glacier" />
        <StatCard
          title="Confirmed Requests"
          value={requestItems.filter((r: any) => r.status === 'confirmed').length}
          icon={FileText}
          color="text-warning"
        />
        <StatCard title="Active Deliveries" value={o.pending_deliveries || 0} icon={Truck} color="text-teal" />
        <StatCard
          title="Weather Risk"
          value={String(risk).toUpperCase()}
          icon={Cloud}
          color={risk === 'severe' ? 'text-critical' : risk === 'high' ? 'text-warning' : 'text-success'}
        />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard title="Total Donations" value={o.total_accepted_donations || 0} icon={Package} color="text-teal" />
        <StatCard title="Delivered" value={o.confirmed_deliveries || 0} icon={CheckCircle} color="text-success" />
        <StatCard title="Fulfilment" value={`${o.demand_fulfilment_pct || 0}%`} icon={TrendingUp} color="text-glacier" />
        <StatCard title="Complete Kits (cap.)" value={o.complete_kits_allocated || 0} icon={Layers} color="text-teal" />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <StatCard title="Shortages" value={o.remaining_shortages || 0} icon={AlertTriangle} color="text-critical" />
        <StatCard
          title="Replanning Events"
          value={o.weather_replanning_events || 0}
          icon={Cloud}
          color="text-warning"
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h3 className="font-semibold flex items-center gap-2">
              <FileText className="w-4 h-4 text-glacier" /> Recent Requests
            </h3>
            <Link
              to="/requests"
              className="text-xs text-glacier hover:underline font-medium"
            >
              View all →
            </Link>
          </div>
          {requestItems.slice(0, 5).map((r: any) => (
            <div
              key={r.request_id}
              className="flex items-center justify-between py-2 border-b border-gray-700/50 last:border-0"
            >
              <div>
                <p className="text-sm font-medium">{r.request_id}</p>
                <p className="text-xs text-gray-500">{r.organisation_id}</p>
              </div>
              <span
                className={`badge ${
                  r.status === 'confirmed'
                    ? 'badge-success'
                    : r.status === 'draft'
                      ? 'badge-neutral'
                      : 'badge-warning'
                }`}
              >
                {r.status}
              </span>
            </div>
          )) || <p className="text-sm text-gray-500">No requests yet</p>}
        </div>

        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h3 className="font-semibold flex items-center gap-2">
              <Truck className="w-4 h-4 text-teal" /> Active Assignments
            </h3>
            <Link
              to="/assignments"
              className="text-xs text-glacier hover:underline font-medium"
            >
              View all →
            </Link>
          </div>
          {assignmentItems
            .filter((a: any) => !['cancelled', 'receipt_confirmed'].includes(a.status))
            .slice(0, 5)
            .map((a: any) => (
              <div
                key={a.assignment_id}
                className="flex items-center justify-between py-2 border-b border-gray-700/50 last:border-0"
              >
                <div>
                  <p className="text-sm font-medium">{a.assignment_id}</p>
                  <p className="text-xs text-gray-500">{a.items?.length || 0} items</p>
                </div>
                <span
                  className={`badge ${
                    a.status === 'open'
                      ? 'badge-info'
                      : a.status === 'claimed'
                        ? 'badge-warning'
                        : 'badge-success'
                  }`}
                >
                  {a.status}
                </span>
              </div>
            )) || <p className="text-sm text-gray-500">No active assignments</p>}
        </div>
      </div>
    </div>
  );
}
