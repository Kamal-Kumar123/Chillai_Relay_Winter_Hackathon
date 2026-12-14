import { BarChart3, TrendingUp, Package, Truck } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { useAnalyticsOverview, useAnalyticsFulfilment, useBenchmark } from '../hooks/useApi';
import LoadingSpinner from '../components/common/LoadingSpinner';
import StatCard from '../components/common/StatCard';

const COLORS = ['#38BDF8', '#14B8A6', '#22C55E', '#F59E0B', '#EF4444', '#8B5CF6', '#EC4899'];

export default function Analytics() {
  const { data: overview, isLoading } = useAnalyticsOverview();
  const { data: fulfilment } = useAnalyticsFulfilment();
  const benchmarkMutation = useBenchmark();

  if (isLoading) return <LoadingSpinner />;
  const o = overview || {} as any;

  const catData = fulfilment?.by_category?.map((c: any) => ({
    name: c.category?.replace('_', ' '),
    Requested: c.requested,
    Allocated: c.allocated,
    Delivered: c.delivered,
  })) || [];

  const pieData = [
    { name: 'Available', value: o.available_resources || 0 },
    { name: 'Reserved', value: o.reserved_resources || 0 },
    { name: 'Dispatched', value: o.dispatched_resources || 0 },
    { name: 'Delivered', value: o.delivered_resources || 0 },
  ].filter(d => d.value > 0);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Impact Analytics</h1>
          <p className="text-sm text-gray-400 mt-1">Real-time metrics from operational data</p>
        </div>
        <button className="btn-secondary" onClick={() => benchmarkMutation.mutate()} disabled={benchmarkMutation.isPending}>
          {benchmarkMutation.isPending ? 'Running...' : '⚡ Run Benchmark'}
        </button>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <StatCard title="Total Donations" value={o.total_accepted_donations || 0} icon={Package} />
        <StatCard title="Fulfilment" value={`${o.demand_fulfilment_pct || 0}%`} icon={TrendingUp} color="text-success" />
        <StatCard title="Deliveries" value={o.confirmed_deliveries || 0} icon={Truck} color="text-teal" />
        <StatCard title="Utilisation" value={`${o.inventory_utilisation_pct || 0}%`} icon={BarChart3} color="text-glacier" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <h3 className="font-semibold mb-4">Fulfilment by Category</h3>
          {catData.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={catData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                <XAxis dataKey="name" tick={{ fill: '#9CA3AF', fontSize: 12 }} />
                <YAxis tick={{ fill: '#9CA3AF', fontSize: 12 }} />
                <Tooltip contentStyle={{ backgroundColor: '#1A2A42', border: '1px solid #374151', borderRadius: 8 }} />
                <Legend />
                <Bar dataKey="Requested" fill="#38BDF8" />
                <Bar dataKey="Allocated" fill="#14B8A6" />
                <Bar dataKey="Delivered" fill="#22C55E" />
              </BarChart>
            </ResponsiveContainer>
          ) : <p className="text-sm text-gray-500 text-center py-8">No data available</p>}
        </div>

        <div className="card">
          <h3 className="font-semibold mb-4">Inventory Distribution</h3>
          {pieData.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie data={pieData} dataKey="value" cx="50%" cy="50%" outerRadius={100} label={({ name, value }: any) => `${name}: ${value}`}>
                  {pieData.map((_: any, i: number) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                </Pie>
                <Tooltip contentStyle={{ backgroundColor: '#1A2A42', border: '1px solid #374151', borderRadius: 8 }} />
              </PieChart>
            </ResponsiveContainer>
          ) : <p className="text-sm text-gray-500 text-center py-8">No data available</p>}
        </div>
      </div>

      {benchmarkMutation.data ? (
        (() => {
          const bd = benchmarkMutation.data as any;
          return (
            <div className="card">
              <h3 className="font-semibold mb-4">⚡ Greedy vs CP-SAT Benchmark</h3>
              <div className="grid grid-cols-3 gap-4">
                <div className="bg-navy rounded-lg p-4 text-center">
                  <p className="text-sm text-gray-400">Greedy</p>
                  <p className="text-2xl font-bold text-warning">{bd?.greedy?.total_allocated || 0}</p>
                  <p className="text-xs text-gray-500">{bd?.greedy?.time_ms || 0}ms</p>
                </div>
                <div className="bg-navy rounded-lg p-4 text-center">
                  <p className="text-sm text-gray-400">CP-SAT</p>
                  <p className="text-2xl font-bold text-success">{bd?.cp_sat?.total_allocated || 0}</p>
                  <p className="text-xs text-gray-500">{bd?.cp_sat?.time_ms || 0}ms</p>
                </div>
                <div className="bg-navy rounded-lg p-4 text-center">
                  <p className="text-sm text-gray-400">Improvement</p>
                  <p className="text-2xl font-bold text-glacier">{bd?.comparison?.improvement_pct || 0}%</p>
                </div>
              </div>
            </div>
          );
        })()
      ) : null}
    </div>
  );
}
