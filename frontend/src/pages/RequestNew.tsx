import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Brain, AlertTriangle, CheckCircle, Edit3 } from 'lucide-react';
import { useExtractNeeds, useCreateRequest } from '../hooks/useApi';
import { useAuthStore } from '../stores/authStore';

export default function RequestNew() {
  const navigate = useNavigate();
  const { user } = useAuthStore();
  const extractMutation = useExtractNeeds();
  const createMutation = useCreateRequest();

  const [text, setText] = useState('');
  const [extracted, setExtracted] = useState<any>(null);
  const [editMode, setEditMode] = useState(false);
  const [items, setItems] = useState<any[]>([]);

  const handleExtract = async () => {
    if (!text.trim()) return;
    try {
      const result = await extractMutation.mutateAsync({ text });
      setExtracted(result);
      setItems(result.items || []);
    } catch (err: any) {
      alert('Extraction failed: ' + (err.message || 'Unknown error'));
    }
  };

  const handleSubmit = async () => {
    const validItems = items.filter((i: any) => i.category && i.quantity && i.quantity > 0);
    if (validItems.length === 0) {
      alert('Please add at least one valid item.');
      return;
    }
    try {
      await createMutation.mutateAsync({
        organisation_id: user?.organisation_id || 'org-ngo-1',
        original_text: text,
        requested_items: validItems.map((i: any) => ({
          category: i.category,
          quantity: i.quantity,
          beneficiary_group: i.beneficiary_group || 'any',
          size: i.size || null,
        })),
        status: 'pending_confirmation',
        beneficiary_group: 'any',
      });
      navigate('/requests');
    } catch (err: any) {
      alert('Failed: ' + (err.message || 'Unknown error'));
    }
  };

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <h1 className="text-2xl font-bold">New Relief Request</h1>

      {/* Natural language input */}
      <div className="card">
        <h3 className="font-semibold mb-3 flex items-center gap-2"><Brain className="w-4 h-4 text-glacier" /> Describe Your Needs</h3>
        <p className="text-sm text-gray-400 mb-3">Write in English, Hindi, or Hinglish. Our AI will extract the requirements.</p>
        <textarea
          className="input-field h-32"
          placeholder="Example: Bhai, yahan 5 bachon ke liye jackets chahiye aur 3 elderly logon ke liye blankets. Kal shaam se pehle pahunch jaye."
          value={text}
          onChange={(e) => setText(e.target.value)}
        />
        <button className="btn-primary mt-3" onClick={handleExtract} disabled={extractMutation.isPending || !text.trim()}>
          {extractMutation.isPending ? 'Extracting...' : '🧠 Extract Requirements'}
        </button>
      </div>

      {/* Extraction results */}
      {extracted && (
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h3 className="font-semibold flex items-center gap-2">
              <CheckCircle className="w-4 h-4 text-success" /> Extracted Requirements
            </h3>
            <button className="text-sm text-glacier flex items-center gap-1" onClick={() => setEditMode(!editMode)}>
              <Edit3 className="w-3 h-3" /> {editMode ? 'Done Editing' : 'Edit'}
            </button>
          </div>

          {extracted.missing_fields?.length > 0 && (
            <div className="bg-warning/10 border border-warning/30 rounded-lg p-3 mb-4">
              <div className="flex items-center gap-2 text-warning text-sm font-medium">
                <AlertTriangle className="w-4 h-4" /> Missing Information
              </div>
              <ul className="text-sm text-gray-300 mt-1 list-disc list-inside">
                {extracted.missing_fields.map((f: string, i: number) => <li key={i}>{f}</li>)}
              </ul>
            </div>
          )}

          <div className="space-y-3">
            {items.map((item: any, idx: number) => (
              <div key={idx} className="bg-navy rounded-lg p-3 border border-gray-700">
                {editMode ? (
                  <div className="grid grid-cols-2 gap-2">
                    <select className="input-field text-sm" value={item.category || ''} onChange={(e) => { const n = [...items]; n[idx] = { ...n[idx], category: e.target.value }; setItems(n); }}>
                      <option value="">Category</option>
                      {['blanket','jacket','socks','winter_shoes','sweater','gloves','winter_cap'].map(c => <option key={c} value={c}>{c}</option>)}
                    </select>
                    <input type="number" className="input-field text-sm" placeholder="Qty" value={item.quantity || ''} onChange={(e) => { const n = [...items]; n[idx] = { ...n[idx], quantity: parseInt(e.target.value) || null }; setItems(n); }} />
                    <select className="input-field text-sm" value={item.beneficiary_group || 'any'} onChange={(e) => { const n = [...items]; n[idx] = { ...n[idx], beneficiary_group: e.target.value }; setItems(n); }}>
                      {['any','adult','child','elderly'].map(g => <option key={g} value={g}>{g}</option>)}
                    </select>
                    <select className="input-field text-sm" value={item.size || ''} onChange={(e) => { const n = [...items]; n[idx] = { ...n[idx], size: e.target.value || null }; setItems(n); }}>
                      <option value="">Size (optional)</option>
                      {['one_size','xs','s','m','l','xl','xxl','child_s','child_m','child_l'].map(s => <option key={s} value={s}>{s}</option>)}
                    </select>
                  </div>
                ) : (
                  <div className="flex items-center gap-4">
                    <span className="badge badge-info">{item.quantity || '?'}×</span>
                    <span className="capitalize">{item.category?.replace('_', ' ') || 'Unknown'}</span>
                    <span className="text-sm text-gray-500">({item.beneficiary_group || 'any'})</span>
                    {item.size && <span className="text-sm text-gray-500">Size: {item.size}</span>}
                  </div>
                )}
              </div>
            ))}
          </div>

          {extracted.destination && (
            <p className="text-sm text-gray-400 mt-3">Destination: {extracted.destination}</p>
          )}
          {extracted.deadline_text && (
            <p className="text-sm text-gray-400 mt-1">Deadline: {extracted.deadline_text}</p>
          )}
          {extracted.notes && <p className="text-sm text-gray-500 mt-1 italic">{extracted.notes}</p>}

          <div className="flex gap-3 mt-4">
            <button className="btn-primary" onClick={handleSubmit} disabled={createMutation.isPending}>
              {createMutation.isPending ? 'Submitting...' : 'Submit Request'}
            </button>
            <button className="btn-secondary" onClick={() => navigate('/requests')}>Cancel</button>
          </div>
        </div>
      )}
    </div>
  );
}
