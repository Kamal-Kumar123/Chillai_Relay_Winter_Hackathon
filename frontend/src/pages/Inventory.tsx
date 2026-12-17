import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Plus, Package, Search, Filter } from 'lucide-react';
import { useInventory, useInventorySummary } from '../hooks/useApi';
import { useAuthStore } from '../stores/authStore';
import { canAddInventory } from '../lib/roles';
import LoadingSpinner from '../components/common/LoadingSpinner';
import EmptyState from '../components/common/EmptyState';
import StatCard from '../components/common/StatCard';

export default function Inventory() {
  const [categoryFilter, setCategoryFilter] = useState('');
  const [search, setSearch] = useState('');
  const { data, isLoading } = useInventory();
  const { data: summary } = useInventorySummary();
  const role = useAuthStore((s) => s.user?.role);
  const showAdd = canAddInventory(role);

  if (isLoading) return <LoadingSpinner />;

  const items = data?.items || [];
  const filtered = items.filter((i: any) => {
    if (categoryFilter && i.category !== categoryFilter) return false;
    if (search && !i.inventory_id.includes(search) && !i.category.includes(search.toLowerCase())) return false;
    return true;
  });

  const categories = [...new Set(items.map((i: any) => i.category))];
  const uniqueItemTypes = new Set(
    items.map(
      (i: any) =>
        `${i.organisation_id}|${i.category}|${i.size}|${i.beneficiary_group}|${i.condition || ''}`,
    ),
  ).size;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Inventory Management</h1>
          <p className="text-sm text-gray-400 mt-1">Track and manage winter relief supplies</p>
        </div>
        {showAdd && (
          <Link to="/inventory/new" className="btn-primary flex items-center gap-2">
            <Plus className="w-4 h-4" /> Add Donation
          </Link>
        )}
      </div>

      {(summary || items.length > 0) && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <StatCard title="Total Items" value={uniqueItemTypes} icon={Package} />
          <StatCard title="Available" value={summary?.total_available ?? 0} icon={Package} color="text-success" />
          <StatCard title="Reserved" value={summary?.total_reserved ?? 0} icon={Package} color="text-warning" />
          <StatCard title="Delivered" value={summary?.total_delivered ?? 0} icon={Package} color="text-teal" />
        </div>
      )}

      <div className="flex gap-4 flex-wrap">
        <div className="relative flex-1 min-w-[200px]">
          <Search className="absolute left-3 top-2.5 w-4 h-4 text-gray-500" />
          <input className="input-field pl-10" placeholder="Search inventory..." value={search} onChange={(e) => setSearch(e.target.value)} />
        </div>
        <select className="input-field w-auto" value={categoryFilter} onChange={(e) => setCategoryFilter(e.target.value)}>
          <option value="">All Categories</option>
          {categories.map((c) => <option key={c} value={c}>{c}</option>)}
        </select>
      </div>

      {filtered.length === 0 ? (
        <EmptyState title="No inventory" message="Add donations to get started." />
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-700">
                <th className="text-left py-3 px-4 text-gray-400 font-medium">ID</th>
                <th className="text-left py-3 px-4 text-gray-400 font-medium">Category</th>
                <th className="text-left py-3 px-4 text-gray-400 font-medium">Size</th>
                <th className="text-left py-3 px-4 text-gray-400 font-medium">Group</th>
                <th className="text-left py-3 px-4 text-gray-400 font-medium">Condition</th>
                <th className="text-right py-3 px-4 text-gray-400 font-medium">Available</th>
                <th className="text-right py-3 px-4 text-gray-400 font-medium">Reserved</th>
                <th className="text-right py-3 px-4 text-gray-400 font-medium">Delivered</th>
                <th className="text-left py-3 px-4 text-gray-400 font-medium">Centre</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map((item: any) => (
                <tr key={item.inventory_id} className="border-b border-gray-800 hover:bg-navy-light/50 transition-colors">
                  <td className="py-3 px-4 font-mono text-xs text-glacier">{item.inventory_id}</td>
                  <td className="py-3 px-4 capitalize">{item.category.replace('_', ' ')}</td>
                  <td className="py-3 px-4 text-gray-400">{item.size}</td>
                  <td className="py-3 px-4 capitalize text-gray-400">{item.beneficiary_group}</td>
                  <td className="py-3 px-4 capitalize text-gray-400">{item.condition || '—'}</td>
                  <td className="py-3 px-4 text-right font-semibold text-success">{item.available_quantity}</td>
                  <td className="py-3 px-4 text-right text-warning">{item.reserved_quantity}</td>
                  <td className="py-3 px-4 text-right text-teal">{item.delivered_quantity}</td>
                  <td className="py-3 px-4 text-xs text-gray-500">{item.organisation_id}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
