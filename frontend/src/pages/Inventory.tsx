import { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { Plus, Package, Search, MapPin, Pencil, MinusCircle } from 'lucide-react';
import {
  useInventory,
  useInventorySummary,
  useOrganisations,
  useUpdateInventory,
  useWithdrawInventory,
} from '../hooks/useApi';
import { useAuthStore } from '../stores/authStore';
import { canAddInventory } from '../lib/roles';
import LoadingSpinner from '../components/common/LoadingSpinner';
import EmptyState from '../components/common/EmptyState';
import StatCard from '../components/common/StatCard';
import CentresMap from '../components/inventory/CentresMap';
import type { InventoryItem } from '../types';

const SIZES = ['one_size', 'xs', 's', 'm', 'l', 'xl', 'xxl', 'child_s', 'child_m', 'child_l'];
const GROUPS = ['any', 'adult', 'child', 'elderly'];
const CONDITIONS = ['new', 'good', 'fair'];

export default function Inventory() {
  const [categoryFilter, setCategoryFilter] = useState('');
  const [centreFilter, setCentreFilter] = useState('');
  const [locationFilter, setLocationFilter] = useState('');
  const [search, setSearch] = useState('');
  const [editItem, setEditItem] = useState<InventoryItem | null>(null);
  const [withdrawItem, setWithdrawItem] = useState<InventoryItem | null>(null);
  const [editForm, setEditForm] = useState({ size: '', beneficiary_group: '', condition: '', donor_name: '' });
  const [withdrawQty, setWithdrawQty] = useState('1');
  const [withdrawReason, setWithdrawReason] = useState('');

  const role = useAuthStore((s) => s.user?.role);
  const userOrgId = useAuthStore((s) => s.user?.organisation_id);
  const isCentre = role === 'collection_centre';

  const { data, isLoading } = useInventory({
    // Centres are hard-scoped on the API; still pass own org for cache clarity
    orgId: isCentre ? userOrgId || undefined : centreFilter || undefined,
    location: locationFilter || undefined,
  });
  const { data: summary } = useInventorySummary();
  const { data: orgsData } = useOrganisations();
  const updateMutation = useUpdateInventory();
  const withdrawMutation = useWithdrawInventory();
  const showAdd = canAddInventory(role);
  const canManage = canAddInventory(role);

  // Map shows all Kashmir hubs with coords; stock list stays API-scoped to own org for centres
  const centres = useMemo(() => {
    return (orgsData?.items || []).filter(
      (o: any) => o.type === 'collection_centre' || String(o.organisation_id || '').includes('centre'),
    );
  }, [orgsData]);

  const myOrg = useMemo(() => {
    if (!userOrgId) return undefined;
    return (orgsData?.items || []).find((o: any) => o.organisation_id === userOrgId);
  }, [orgsData, userOrgId]);

  if (isLoading) return <LoadingSpinner />;

  const items = data?.items || [];
  const filtered = items.filter((i: any) => {
    if (categoryFilter && i.category !== categoryFilter) return false;
    if (
      search &&
      !i.inventory_id.includes(search) &&
      !i.category.includes(search.toLowerCase()) &&
      !(i.donor_name || '').toLowerCase().includes(search.toLowerCase()) &&
      !(i.centre_name || '').toLowerCase().includes(search.toLowerCase()) &&
      !(i.location_name || '').toLowerCase().includes(search.toLowerCase())
    ) {
      return false;
    }
    return true;
  });

  const categories = [...new Set(items.map((i: any) => i.category))];
  const locations = [
    ...new Set(
      items
        .map((i: any) => i.location_name)
        .filter(Boolean)
        .concat(centres.map((c: any) => c.location_name).filter(Boolean)),
    ),
  ] as string[];

  const uniqueItemTypes = new Set(
    items.map(
      (i: any) =>
        `${i.organisation_id}|${i.location_name || ''}|${i.category}|${i.size}|${i.beneficiary_group}|${i.condition || ''}`,
    ),
  ).size;

  const byLocation = summary?.by_location || {};

  const openEdit = (item: InventoryItem) => {
    setEditItem(item);
    setEditForm({
      size: item.size || 'one_size',
      beneficiary_group: item.beneficiary_group || 'any',
      condition: item.condition || 'new',
      donor_name: item.donor_name || '',
    });
  };

  const saveEdit = async () => {
    if (!editItem) return;
    try {
      await updateMutation.mutateAsync({
        id: editItem.inventory_id,
        data: {
          size: editForm.size,
          beneficiary_group: editForm.beneficiary_group,
          condition: editForm.condition,
          donor_name: editForm.donor_name.trim(),
        },
      });
      setEditItem(null);
    } catch (err: any) {
      alert(err?.message || 'Update failed');
    }
  };

  const saveWithdraw = async () => {
    if (!withdrawItem) return;
    const qty = parseInt(withdrawQty, 10);
    if (!Number.isFinite(qty) || qty < 1) {
      alert('Quantity must be at least 1');
      return;
    }
    if (!withdrawReason.trim()) {
      alert('Reason is required');
      return;
    }
    try {
      await withdrawMutation.mutateAsync({
        id: withdrawItem.inventory_id,
        quantity: qty,
        reason: withdrawReason.trim(),
      });
      setWithdrawItem(null);
      setWithdrawQty('1');
      setWithdrawReason('');
    } catch (err: any) {
      alert(err?.message || 'Withdraw failed');
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Inventory Management</h1>
          <p className="text-sm text-gray-400 mt-1">
            Location-wise winter stock — donors can see which centre holds their donation
          </p>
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

      <div className="card">
        <h3 className="text-sm font-semibold text-gray-300 mb-3 flex items-center gap-2">
          <MapPin className="w-4 h-4 text-glacier" /> Collection centres map
        </h3>
        <CentresMap
          centres={centres}
          stockByLocation={byLocation}
          highlightOrganisationId={isCentre ? userOrgId || undefined : undefined}
          highlightHubId={isCentre ? (myOrg as any)?.hub_organisation_id : undefined}
          highlightLocationName={isCentre ? (myOrg as any)?.location_name : undefined}
        />
      </div>

      {Object.keys(byLocation).length > 0 && (
        <div className="card">
          <h3 className="text-sm font-semibold text-gray-300 mb-3 flex items-center gap-2">
            <MapPin className="w-4 h-4 text-glacier" /> Available by location
          </h3>
          <div className="flex flex-wrap gap-2">
            {Object.entries(byLocation).map(([loc, qty]) => (
              <button
                key={loc}
                type="button"
                className={`text-xs px-3 py-1.5 rounded-lg border transition ${
                  locationFilter === loc
                    ? 'border-glacier bg-glacier/15 text-glacier'
                    : 'border-gray-700 text-gray-400 hover:border-gray-500'
                }`}
                onClick={() => setLocationFilter(locationFilter === loc ? '' : loc)}
              >
                {loc}: <span className="text-white font-medium">{qty as number}</span>
              </button>
            ))}
          </div>
        </div>
      )}

      <div className="flex gap-4 flex-wrap">
        <div className="relative flex-1 min-w-[200px]">
          <Search className="absolute left-3 top-2.5 w-4 h-4 text-gray-500" />
          <input
            className="input-field pl-10"
            placeholder="Search id, category, donor, centre…"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            spellCheck={false}
          />
        </div>
        {!isCentre && (
          <select className="input-field w-auto" value={centreFilter} onChange={(e) => setCentreFilter(e.target.value)}>
            <option value="">All centres</option>
            {centres.map((c: any) => (
              <option key={c.organisation_id} value={c.organisation_id}>
                {c.name}
              </option>
            ))}
          </select>
        )}
        <select className="input-field w-auto" value={locationFilter} onChange={(e) => setLocationFilter(e.target.value)}>
          <option value="">All locations</option>
          {locations.map((loc) => (
            <option key={loc} value={loc}>
              {loc}
            </option>
          ))}
        </select>
        <select className="input-field w-auto" value={categoryFilter} onChange={(e) => setCategoryFilter(e.target.value)}>
          <option value="">All Categories</option>
          {categories.map((c) => (
            <option key={c} value={c}>
              {c}
            </option>
          ))}
        </select>
      </div>

      {filtered.length === 0 ? (
        <EmptyState title="No inventory" message="Add donations at a collection centre to get started." />
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-700">
                <th className="text-left py-3 px-4 text-gray-400 font-medium">ID</th>
                <th className="text-left py-3 px-4 text-gray-400 font-medium">Centre</th>
                <th className="text-left py-3 px-4 text-gray-400 font-medium">Location</th>
                <th className="text-left py-3 px-4 text-gray-400 font-medium">Donor</th>
                <th className="text-left py-3 px-4 text-gray-400 font-medium">Category</th>
                <th className="text-left py-3 px-4 text-gray-400 font-medium">Size</th>
                <th className="text-left py-3 px-4 text-gray-400 font-medium">Condition</th>
                <th className="text-right py-3 px-4 text-gray-400 font-medium">Available</th>
                {canManage && <th className="text-right py-3 px-4 text-gray-400 font-medium">Actions</th>}
              </tr>
            </thead>
            <tbody>
              {filtered.map((item: any) => (
                <tr key={item.inventory_id} className="border-b border-gray-800 hover:bg-navy-light/50 transition-colors">
                  <td className="py-3 px-4 font-mono text-xs text-glacier">{item.inventory_id}</td>
                  <td className="py-3 px-4 text-gray-300">{item.centre_name || item.organisation_id}</td>
                  <td className="py-3 px-4 text-gray-400">{item.location_name || '—'}</td>
                  <td className="py-3 px-4 text-gray-400">{item.donor_name || '—'}</td>
                  <td className="py-3 px-4 capitalize">{item.category.replace('_', ' ')}</td>
                  <td className="py-3 px-4 text-gray-400">{item.size}</td>
                  <td className="py-3 px-4 capitalize text-gray-400">{item.condition || '—'}</td>
                  <td className="py-3 px-4 text-right font-semibold text-success">{item.available_quantity}</td>
                  {canManage && (
                    <td className="py-3 px-4 text-right whitespace-nowrap">
                      <button
                        type="button"
                        className="text-glacier hover:underline text-xs mr-3"
                        onClick={() => openEdit(item)}
                      >
                        <Pencil className="w-3 h-3 inline mr-1" />
                        Edit
                      </button>
                      <button
                        type="button"
                        className="text-warning hover:underline text-xs"
                        onClick={() => {
                          setWithdrawItem(item);
                          setWithdrawQty('1');
                          setWithdrawReason('');
                        }}
                        disabled={item.available_quantity < 1}
                      >
                        <MinusCircle className="w-3 h-3 inline mr-1" />
                        Withdraw
                      </button>
                    </td>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {editItem && (
        <div className="fixed inset-0 z-[5000] bg-black/70 flex items-center justify-center p-4">
          <div className="card max-w-md w-full space-y-3 relative z-[5001] shadow-2xl">
            <h3 className="font-semibold text-white">Edit {editItem.inventory_id}</h3>
            <label className="block text-xs text-gray-400">Size
              <select className="input-field mt-1" value={editForm.size} onChange={(e) => setEditForm({ ...editForm, size: e.target.value })}>
                {SIZES.map((s) => <option key={s} value={s}>{s}</option>)}
              </select>
            </label>
            <label className="block text-xs text-gray-400">Group
              <select className="input-field mt-1" value={editForm.beneficiary_group} onChange={(e) => setEditForm({ ...editForm, beneficiary_group: e.target.value })}>
                {GROUPS.map((g) => <option key={g} value={g}>{g}</option>)}
              </select>
            </label>
            <label className="block text-xs text-gray-400">Condition
              <select className="input-field mt-1" value={editForm.condition} onChange={(e) => setEditForm({ ...editForm, condition: e.target.value })}>
                {CONDITIONS.map((c) => <option key={c} value={c}>{c}</option>)}
              </select>
            </label>
            <label className="block text-xs text-gray-400">Donor name
              <input className="input-field mt-1" value={editForm.donor_name} onChange={(e) => setEditForm({ ...editForm, donor_name: e.target.value })} spellCheck={false} />
            </label>
            <div className="flex gap-2 pt-2">
              <button className="btn-primary" onClick={saveEdit} disabled={updateMutation.isPending}>Save</button>
              <button className="btn-secondary" onClick={() => setEditItem(null)}>Cancel</button>
            </div>
          </div>
        </div>
      )}

      {withdrawItem && (
        <div className="fixed inset-0 z-[5000] bg-black/70 flex items-center justify-center p-4">
          <div className="card max-w-md w-full space-y-3 relative z-[5001] shadow-2xl">
            <h3 className="font-semibold text-white">Withdraw from {withdrawItem.inventory_id}</h3>
            <p className="text-xs text-gray-400">Available: {withdrawItem.available_quantity}</p>
            <label className="block text-xs text-gray-400">Quantity
              <input type="number" min={1} max={withdrawItem.available_quantity} className="input-field mt-1" value={withdrawQty} onChange={(e) => setWithdrawQty(e.target.value)} />
            </label>
            <label className="block text-xs text-gray-400">Reason
              <input className="input-field mt-1" placeholder="Damaged / transferred / counting error…" value={withdrawReason} onChange={(e) => setWithdrawReason(e.target.value)} spellCheck={false} />
            </label>
            <div className="flex gap-2 pt-2">
              <button className="btn-primary" onClick={saveWithdraw} disabled={withdrawMutation.isPending}>
                {withdrawMutation.isPending ? 'Withdrawing…' : 'Confirm withdraw'}
              </button>
              <button className="btn-secondary" onClick={() => setWithdrawItem(null)} disabled={withdrawMutation.isPending}>Cancel</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
