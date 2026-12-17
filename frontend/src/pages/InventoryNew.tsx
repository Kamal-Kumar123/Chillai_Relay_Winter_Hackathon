import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useCreateInventory } from '../hooks/useApi';
import { useAuthStore } from '../stores/authStore';

const CATEGORIES = ['blanket', 'jacket', 'socks', 'winter_shoes', 'sweater', 'gloves', 'winter_cap'];
const SIZES = ['one_size', 'xs', 's', 'm', 'l', 'xl', 'xxl', 'child_s', 'child_m', 'child_l'];
const GROUPS = ['any', 'adult', 'child', 'elderly'];
const CONDITIONS = ['new', 'good', 'fair'];

export default function InventoryNew() {
  const navigate = useNavigate();
  const { user } = useAuthStore();
  const createMutation = useCreateInventory();
  const [form, setForm] = useState({
    category: 'blanket',
    size: 'one_size',
    beneficiary_group: 'any',
    condition: 'new',
  });
  const [quantityText, setQuantityText] = useState('1');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const qty = parseInt(quantityText, 10);
    if (!Number.isFinite(qty) || qty < 1) {
      alert('Quantity must be at least 1');
      return;
    }
    try {
      await createMutation.mutateAsync({
        ...form,
        total_accepted_quantity: qty,
        organisation_id: user?.organisation_id || 'org-centre-1',
      });
      navigate('/inventory');
    } catch (err: any) {
      alert(err.message || 'Failed to create inventory');
    }
  };

  return (
    <div className="max-w-xl mx-auto">
      <h1 className="text-2xl font-bold mb-6">Add Donation</h1>
      <form onSubmit={handleSubmit} className="card space-y-4">
        <div>
          <label className="block text-sm text-gray-400 mb-1">Category</label>
          <select className="input-field" value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}>
            {CATEGORIES.map((c) => <option key={c} value={c}>{c.replace('_', ' ')}</option>)}
          </select>
        </div>
        <div>
          <label className="block text-sm text-gray-400 mb-1">Size</label>
          <select className="input-field" value={form.size} onChange={(e) => setForm({ ...form, size: e.target.value })}>
            {SIZES.map((s) => <option key={s} value={s}>{s}</option>)}
          </select>
        </div>
        <div>
          <label className="block text-sm text-gray-400 mb-1">Beneficiary Group</label>
          <select className="input-field" value={form.beneficiary_group} onChange={(e) => setForm({ ...form, beneficiary_group: e.target.value })}>
            {GROUPS.map((g) => <option key={g} value={g}>{g}</option>)}
          </select>
        </div>
        <div>
          <label className="block text-sm text-gray-400 mb-1">Condition</label>
          <select className="input-field" value={form.condition} onChange={(e) => setForm({ ...form, condition: e.target.value })}>
            {CONDITIONS.map((c) => <option key={c} value={c}>{c}</option>)}
          </select>
        </div>
        <div>
          <label className="block text-sm text-gray-400 mb-1">Quantity</label>
          <input
            type="number"
            min={1}
            className="input-field"
            value={quantityText}
            onChange={(e) => setQuantityText(e.target.value)}
            onBlur={() => {
              if (quantityText.trim() === '') setQuantityText('1');
            }}
          />
        </div>
        <div className="flex gap-3 pt-2">
          <button type="submit" className="btn-primary" disabled={createMutation.isPending}>
            {createMutation.isPending ? 'Creating...' : 'Add Donation'}
          </button>
          <button type="button" className="btn-secondary" onClick={() => navigate('/inventory')}>Cancel</button>
        </div>
      </form>
    </div>
  );
}
