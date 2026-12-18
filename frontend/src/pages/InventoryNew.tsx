import { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { CheckCircle, MapPin, Building2, User, Mail, MessageSquare, Copy } from 'lucide-react';
import { useCreateInventory, useOrganisations } from '../hooks/useApi';
import { useAuthStore } from '../stores/authStore';
import { copyReceiptText, sendEmailReceipt, sendPhoneReceipt } from '../lib/donationReceipt';
import type { InventoryItem } from '../types';

const CATEGORIES = ['blanket', 'jacket', 'socks', 'winter_shoes', 'sweater', 'gloves', 'winter_cap'];
const SIZES = ['one_size', 'xs', 's', 'm', 'l', 'xl', 'xxl', 'child_s', 'child_m', 'child_l'];
const GROUPS = ['any', 'adult', 'child', 'elderly'];
const CONDITIONS = ['new', 'good', 'fair'];

export default function InventoryNew() {
  const navigate = useNavigate();
  const createMutation = useCreateInventory();
  const { data: orgsData } = useOrganisations();
  const role = useAuthStore((s) => s.user?.role);
  const userOrgId = useAuthStore((s) => s.user?.organisation_id);
  const isCentre = role === 'collection_centre';

  const centres = useMemo(() => {
    const all = (orgsData?.items || []).filter(
      (o: any) => o.type === 'collection_centre' || String(o.organisation_id || '').includes('centre'),
    );
    if (isCentre && userOrgId) {
      return all.filter((o: any) => o.organisation_id === userOrgId);
    }
    return all;
  }, [orgsData, isCentre, userOrgId]);

  const [form, setForm] = useState({
    organisation_id: '',
    category: 'blanket',
    size: 'one_size',
    beneficiary_group: 'any',
    condition: 'new',
    donor_name: '',
  });
  const [quantityText, setQuantityText] = useState('1');
  const [receipt, setReceipt] = useState<InventoryItem | null>(null);
  const [donorEmail, setDonorEmail] = useState('');
  const [donorPhone, setDonorPhone] = useState('');
  const [shareMsg, setShareMsg] = useState('');
  const [shareBusy, setShareBusy] = useState(false);

  useEffect(() => {
    if (isCentre && userOrgId) {
      setForm((f) => ({ ...f, organisation_id: userOrgId }));
    }
  }, [isCentre, userOrgId]);

  const selectedCentre = centres.find((c: any) => c.organisation_id === form.organisation_id);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const qty = parseInt(quantityText, 10);
    const orgId = isCentre ? userOrgId || form.organisation_id : form.organisation_id;
    if (!orgId) {
      alert('Select a collection centre / location.');
      return;
    }
    if (!Number.isFinite(qty) || qty < 1) {
      alert('Quantity must be at least 1');
      return;
    }
    if (qty > 100000) {
      alert('Quantity cannot exceed 100,000 per donation entry.');
      return;
    }
    try {
      const created = await createMutation.mutateAsync({
        organisation_id: orgId,
        category: form.category,
        size: form.size,
        beneficiary_group: form.beneficiary_group,
        condition: form.condition,
        total_accepted_quantity: qty,
        centre_name: selectedCentre?.name || '',
        location_name: selectedCentre?.location_name || '',
        donor_name: form.donor_name.trim(),
      });
      setReceipt(created);
    } catch (err: any) {
      alert(err.message || 'Failed to create inventory');
    }
  };

  if (receipt) {
    return (
      <div className="max-w-xl mx-auto space-y-4">
        <div className="card border border-success/30">
          <div className="flex items-center gap-2 text-success mb-3">
            <CheckCircle className="w-5 h-5" />
            <h1 className="text-xl font-bold">Donation recorded</h1>
          </div>
          <p className="text-sm text-gray-400 mb-4">
            Share this with the donor — they can see exactly where their contribution is held.
          </p>
          <div className="space-y-2 text-sm">
            <p>
              <span className="text-gray-500">Receipt ID:</span>{' '}
              <span className="font-mono text-glacier">{receipt.inventory_id}</span>
            </p>
            {receipt.donor_name && (
              <p className="flex items-center gap-2">
                <User className="w-3.5 h-3.5 text-gray-500" />
                Donor: <span className="text-white">{receipt.donor_name}</span>
              </p>
            )}
            <p className="flex items-center gap-2">
              <Building2 className="w-3.5 h-3.5 text-gray-500" />
              Centre: <span className="text-white">{receipt.centre_name || receipt.organisation_id}</span>
            </p>
            <p className="flex items-center gap-2">
              <MapPin className="w-3.5 h-3.5 text-gray-500" />
              Location: <span className="text-white">{receipt.location_name || '—'}</span>
            </p>
            <p>
              Items:{' '}
              <span className="text-white capitalize">
                {receipt.total_accepted_quantity}× {receipt.category.replace('_', ' ')}
              </span>{' '}
              ({receipt.size}, {receipt.condition})
            </p>
          </div>
          <div className="border-t border-gray-700 pt-4 mt-4 space-y-3">
            <p className="text-sm font-medium text-gray-300">Send receipt to donor</p>
            <input
              className="input-field text-sm"
              type="email"
              placeholder="Donor email (optional)"
              value={donorEmail}
              onChange={(e) => setDonorEmail(e.target.value)}
              spellCheck={false}
            />
            <input
              className="input-field text-sm"
              type="tel"
              placeholder="Donor phone for SMS (optional)"
              value={donorPhone}
              onChange={(e) => setDonorPhone(e.target.value)}
              spellCheck={false}
            />
            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                className="btn-secondary text-sm"
                disabled={shareBusy}
                onClick={async () => {
                  setShareBusy(true);
                  setShareMsg('');
                  const res = await sendEmailReceipt(receipt, donorEmail.trim());
                  setShareMsg(res.message);
                  setShareBusy(false);
                }}
              >
                <Mail className="w-3.5 h-3.5 inline mr-1" />
                Email receipt
              </button>
              <button
                type="button"
                className="btn-secondary text-sm"
                disabled={shareBusy}
                onClick={async () => {
                  setShareBusy(true);
                  setShareMsg('');
                  const res = await sendPhoneReceipt(
                    receipt,
                    donorPhone.trim(),
                    donorEmail.trim(),
                  );
                  setShareMsg(res.message);
                  setShareBusy(false);
                }}
              >
                <MessageSquare className="w-3.5 h-3.5 inline mr-1" />
                SMS / WhatsApp text
              </button>
              <button
                type="button"
                className="btn-secondary text-sm"
                onClick={async () => {
                  const ok = await copyReceiptText(receipt);
                  setShareMsg(ok ? 'Receipt copied — paste into WhatsApp / SMS.' : 'Copy failed');
                }}
              >
                <Copy className="w-3.5 h-3.5 inline mr-1" />
                Copy text
              </button>
            </div>
            {shareMsg && (
              <p className={`text-xs ${shareMsg.toLowerCase().includes('fail') || shareMsg.toLowerCase().includes('not configured') || shareMsg.toLowerCase().includes('required') || shareMsg.toLowerCase().includes('valid') ? 'text-critical' : 'text-teal'}`}>
                {shareMsg}
              </p>
            )}
            <p className="text-xs text-gray-500">
              One-click send: EmailJS (email) + Fast2SMS (phone). No Outlook / Messages app.
            </p>
          </div>

          <div className="flex gap-3 mt-6">
            <button className="btn-primary" onClick={() => navigate('/inventory')}>
              View stock by location
            </button>
            <button
              className="btn-secondary"
              onClick={() => {
                setReceipt(null);
                setShareMsg('');
                setDonorEmail('');
                setDonorPhone('');
                setQuantityText('1');
                setForm((f) => ({ ...f, donor_name: '' }));
              }}
            >
              Add another
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-xl mx-auto">
      <h1 className="text-2xl font-bold mb-2">Add Donation</h1>
      <p className="text-sm text-gray-400 mb-6">
        Record stock at a specific collection centre so donors know where items are held.
      </p>
      <form onSubmit={handleSubmit} className="card space-y-4">
        <div>
          <label className="block text-sm text-gray-400 mb-1">Collection centre / location *</label>
          <select
            className="input-field"
            value={form.organisation_id}
            onChange={(e) => setForm({ ...form, organisation_id: e.target.value })}
            required
            disabled={isCentre}
          >
            <option value="">Select centre…</option>
            {centres.map((c: any) => (
              <option key={c.organisation_id} value={c.organisation_id}>
                {c.name} — {c.location_name || c.organisation_id}
              </option>
            ))}
          </select>
          {isCentre && (
            <p className="text-xs text-gray-500 mt-1">Donations are recorded only for your centre.</p>
          )}
          {selectedCentre && (
            <p className="text-xs text-teal mt-1 flex items-center gap-1">
              <MapPin className="w-3 h-3" />
              Stock will be stored at {selectedCentre.location_name || selectedCentre.name}
            </p>
          )}
          {centres.length === 0 && (
            <p className="text-xs text-warning mt-1">
              No centres loaded yet — restart backend so default Kashmir centres seed.
            </p>
          )}
        </div>
        <div>
          <label className="block text-sm text-gray-400 mb-1">Donor name (optional)</label>
          <input
            className="input-field"
            placeholder="e.g. Rohan Sharma / Anonymous community drive"
            value={form.donor_name}
            onChange={(e) => setForm({ ...form, donor_name: e.target.value })}
            spellCheck={false}
          />
        </div>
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
            {createMutation.isPending ? 'Saving…' : 'Add Donation'}
          </button>
          <button type="button" className="btn-secondary" onClick={() => navigate('/inventory')}>Cancel</button>
        </div>
      </form>
    </div>
  );
}
