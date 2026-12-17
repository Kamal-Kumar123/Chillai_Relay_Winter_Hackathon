import { useMemo, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Brain, AlertTriangle, CheckCircle, Edit3, Loader2, BookOpen, Sparkles } from 'lucide-react';
import {
  useExtractNeeds,
  useCreateRequest,
  useOrganisations,
  useKnowledgeSearch,
} from '../hooks/useApi';
import { useAuthStore } from '../stores/authStore';

export default function RequestNew() {
  const navigate = useNavigate();
  const { user } = useAuthStore();
  const extractMutation = useExtractNeeds();
  const createMutation = useCreateRequest();
  const knowledgeMutation = useKnowledgeSearch();
  const { data: orgsData } = useOrganisations();

  const centres = useMemo(
    () =>
      (orgsData?.items || []).filter(
        (o: any) => o.type === 'collection_centre' || String(o.organisation_id || '').includes('centre'),
      ),
    [orgsData],
  );

  const shelterHints = useMemo(
    () =>
      (orgsData?.items || [])
        .filter((o: any) => o.type === 'ngo' || o.location_name)
        .map((o: any) => `${o.name}${o.location_name ? ` — ${o.location_name}` : ''}`),
    [orgsData],
  );

  const [text, setText] = useState('');
  const [extracted, setExtracted] = useState<any>(null);
  const [editMode, setEditMode] = useState(false);
  const [items, setItems] = useState<any[]>([]);
  const [destination, setDestination] = useState('');
  const [deadline, setDeadline] = useState('');
  const [notes, setNotes] = useState('');
  const [knowledgeTip, setKnowledgeTip] = useState<string | null>(null);

  const loadKnowledgeTip = async (querySeed: string) => {
    const q = querySeed.trim();
    if (!q || q.length < 8) return;
    try {
      const res = await knowledgeMutation.mutateAsync({
        query: `winter relief guidance for: ${q.slice(0, 180)}`,
        top_k: 3,
      });
      const answer = (res as any)?.answer;
      if (answer && typeof answer === 'string') {
        // Keep tip short for the side panel
        const short = answer.replace(/\s+/g, ' ').trim().slice(0, 420);
        setKnowledgeTip(short + (answer.length > 420 ? '…' : ''));
      }
    } catch {
      // Knowledge tip is optional — ignore failures
      setKnowledgeTip(null);
    }
  };

  const handleExtract = async () => {
    if (!text.trim()) return;
    setKnowledgeTip(null);
    try {
      const result = await extractMutation.mutateAsync({ text });
      setExtracted(result);
      setItems(result.items || []);
      setDestination(result.destination || '');
      setDeadline(result.deadline_text || result.deadline_iso || '');
      setNotes(result.notes || '');
      void loadKnowledgeTip(
        [result.destination, ...(result.items || []).map((i: any) => i.category)].filter(Boolean).join(' ') || text,
      );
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
        destination: destination.trim() || null,
        deadline: deadline.trim() || null,
        notes: notes.trim() || null,
        status: 'pending_confirmation',
        beneficiary_group: 'any',
      });
      navigate('/requests');
    } catch (err: any) {
      alert('Failed: ' + (err.message || 'Unknown error'));
    }
  };

  const isAi = extracted?.extraction_mode === 'ai';
  const isFallback = extracted?.extraction_mode === 'fallback';

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <h1 className="text-2xl font-bold">New Relief Request</h1>

      <div className="card">
        <h3 className="font-semibold mb-3 flex items-center gap-2">
          <Brain className="w-4 h-4 text-glacier" /> Describe Your Needs
        </h3>
        <p className="text-sm text-gray-400 mb-3">
          Write in English, Hindi, or Hinglish. Our AI will extract the requirements.
        </p>
        <textarea
          className="input-field h-32"
          placeholder="Example: Bhai, yahan 5 bachon ke liye jackets chahiye aur 3 elderly logon ke liye blankets. Kal shaam se pehle pahunch jaye."
          value={text}
          onChange={(e) => setText(e.target.value)}
          spellCheck={false}
          autoCorrect="off"
          autoCapitalize="off"
          disabled={extractMutation.isPending}
        />
        <button
          className="btn-primary mt-3 inline-flex items-center gap-2"
          onClick={handleExtract}
          disabled={extractMutation.isPending || !text.trim()}
        >
          {extractMutation.isPending ? (
            <>
              <Loader2 className="w-4 h-4 animate-spin" />
              Extracting with AI…
            </>
          ) : (
            <>🧠 Extract Requirements</>
          )}
        </button>
        {extractMutation.isPending && (
          <p className="text-xs text-gray-500 mt-2">Calling Groq / LLM — usually a few seconds…</p>
        )}
      </div>

      {extracted && (
        <div className="card">
          <div className="flex items-center justify-between mb-4 gap-3 flex-wrap">
            <h3 className="font-semibold flex items-center gap-2">
              <CheckCircle className="w-4 h-4 text-success" /> Extracted Requirements
            </h3>
            <div className="flex items-center gap-2">
              {isAi && (
                <span className="badge badge-success inline-flex items-center gap-1">
                  <Sparkles className="w-3 h-3" /> AI extracted ({extracted.provider || 'llm'})
                </span>
              )}
              {isFallback && (
                <span className="badge badge-warning" title={extracted.ai_error || ''}>
                  Keyword fallback — review carefully
                </span>
              )}
              {!isAi && !isFallback && (
                <span className="badge badge-info">Extracted</span>
              )}
              <button className="text-sm text-glacier flex items-center gap-1" onClick={() => setEditMode(!editMode)}>
                <Edit3 className="w-3 h-3" /> {editMode ? 'Done Editing' : 'Edit'}
              </button>
            </div>
          </div>

          {extracted.missing_fields?.length > 0 && (
            <div className="bg-warning/10 border border-warning/30 rounded-lg p-3 mb-4">
              <div className="flex items-center gap-2 text-warning text-sm font-medium">
                <AlertTriangle className="w-4 h-4" /> Missing Information
              </div>
              <ul className="text-sm text-gray-300 mt-1 list-disc list-inside">
                {extracted.missing_fields.map((f: string, i: number) => (
                  <li key={i}>{f}</li>
                ))}
              </ul>
            </div>
          )}

          <div className="space-y-3">
            {items.map((item: any, idx: number) => (
              <div key={idx} className="bg-navy rounded-lg p-3 border border-gray-700">
                {editMode ? (
                  <div className="grid grid-cols-2 gap-2">
                    <select
                      className="input-field text-sm"
                      value={item.category || ''}
                      onChange={(e) => {
                        const n = [...items];
                        n[idx] = { ...n[idx], category: e.target.value };
                        setItems(n);
                      }}
                    >
                      <option value="">Category</option>
                      {['blanket', 'jacket', 'socks', 'winter_shoes', 'sweater', 'gloves', 'winter_cap'].map((c) => (
                        <option key={c} value={c}>
                          {c}
                        </option>
                      ))}
                    </select>
                    <input
                      type="number"
                      className="input-field text-sm"
                      placeholder="Qty"
                      value={item.quantity || ''}
                      onChange={(e) => {
                        const n = [...items];
                        n[idx] = { ...n[idx], quantity: parseInt(e.target.value) || null };
                        setItems(n);
                      }}
                    />
                    <select
                      className="input-field text-sm"
                      value={item.beneficiary_group || 'any'}
                      onChange={(e) => {
                        const n = [...items];
                        n[idx] = { ...n[idx], beneficiary_group: e.target.value };
                        setItems(n);
                      }}
                    >
                      {['any', 'adult', 'child', 'elderly'].map((g) => (
                        <option key={g} value={g}>
                          {g}
                        </option>
                      ))}
                    </select>
                    <select
                      className="input-field text-sm"
                      value={item.size || ''}
                      onChange={(e) => {
                        const n = [...items];
                        n[idx] = { ...n[idx], size: e.target.value || null };
                        setItems(n);
                      }}
                    >
                      <option value="">Size (optional)</option>
                      {['one_size', 'xs', 's', 'm', 'l', 'xl', 'xxl', 'child_s', 'child_m', 'child_l'].map((s) => (
                        <option key={s} value={s}>
                          {s}
                        </option>
                      ))}
                    </select>
                  </div>
                ) : (
                  <div className="flex items-center gap-4 flex-wrap">
                    <span className="badge badge-info">{item.quantity || '?'}×</span>
                    <span className="capitalize">{item.category?.replace('_', ' ') || 'Unknown'}</span>
                    <span className="text-sm text-gray-500">({item.beneficiary_group || 'any'})</span>
                    {item.size && <span className="text-sm text-gray-500">Size: {item.size}</span>}
                  </div>
                )}
              </div>
            ))}
          </div>

          <div className="mt-4 space-y-2">
            <label className="block text-xs text-gray-400">
              Destination
              <input
                className="input-field mt-1 text-sm"
                list="destination-suggestions"
                value={destination}
                onChange={(e) => setDestination(e.target.value)}
                placeholder="Pick a centre/location or type shelter name"
                spellCheck={false}
              />
              <datalist id="destination-suggestions">
                {centres.map((c: any) => (
                  <option key={c.organisation_id} value={`${c.name} — ${c.location_name || ''}`} />
                ))}
                {shelterHints.map((h: string) => (
                  <option key={h} value={h} />
                ))}
                <option value="Sonamarg Relief Shelter near Baltal road" />
                <option value="Srinagar Transit Camp" />
              </datalist>
            </label>
            <p className="text-[11px] text-gray-500">
              Suggestions include collection centres (Srinagar, Sonamarg, …) — type to refine.
            </p>
            <label className="block text-xs text-gray-400">
              Deadline
              <input
                className="input-field mt-1 text-sm"
                value={deadline}
                onChange={(e) => setDeadline(e.target.value)}
                placeholder="e.g. kal subah se pehle"
                spellCheck={false}
              />
            </label>
            <label className="block text-xs text-gray-400">
              Notes
              <input
                className="input-field mt-1 text-sm"
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                placeholder="Priority / weather urgency…"
                spellCheck={false}
              />
            </label>
          </div>

          {(knowledgeTip || knowledgeMutation.isPending) && (
            <div className="mt-4 rounded-lg border border-glacier/25 bg-glacier/5 p-3">
              <div className="flex items-center justify-between gap-2 mb-2">
                <h4 className="text-sm font-medium text-glacier flex items-center gap-2">
                  <BookOpen className="w-4 h-4" /> Knowledge tip
                </h4>
                <Link to="/knowledge" className="text-xs text-gray-400 hover:text-glacier">
                  Open Knowledge →
                </Link>
              </div>
              {knowledgeMutation.isPending ? (
                <p className="text-xs text-gray-500 flex items-center gap-2">
                  <Loader2 className="w-3 h-3 animate-spin" /> Looking up guidelines…
                </p>
              ) : (
                <p className="text-sm text-gray-300 leading-relaxed">{knowledgeTip}</p>
              )}
            </div>
          )}

          <div className="flex gap-3 mt-4">
            <button className="btn-primary" onClick={handleSubmit} disabled={createMutation.isPending}>
              {createMutation.isPending ? 'Submitting...' : 'Submit Request'}
            </button>
            <button className="btn-secondary" onClick={() => navigate('/requests')}>
              Cancel
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
