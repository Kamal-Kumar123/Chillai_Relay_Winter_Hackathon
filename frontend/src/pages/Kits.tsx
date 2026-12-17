import { useEffect, useState } from 'react';
import { Package, Layers, AlertTriangle } from 'lucide-react';
import { useKitTemplates, useCalculateKits } from '../hooks/useApi';
import LoadingSpinner from '../components/common/LoadingSpinner';

export default function Kits() {
  const { data: templates, isLoading } = useKitTemplates();
  const calcMutation = useCalculateKits();
  const [templateId, setTemplateId] = useState('');
  const [beneficiary, setBeneficiary] = useState('');
  const [size, setSize] = useState('');
  const [result, setResult] = useState<any>(null);

  const list = Array.isArray(templates) ? templates : [];

  useEffect(() => {
    if (!templateId && list.length > 0) {
      setTemplateId(list[0].template_id);
    }
  }, [list, templateId]);

  const handleEvaluate = async () => {
    try {
      const res = await calcMutation.mutateAsync({
        template_id: templateId || null,
        beneficiary_group: beneficiary || null,
        size: size || null,
      });
      setResult(res);
    } catch (err: any) {
      alert(err?.message || 'Kit calculation failed');
    }
  };

  const handleEvaluateAll = async () => {
    try {
      const res = await calcMutation.mutateAsync({
        template_id: null,
        beneficiary_group: beneficiary || null,
        size: size || null,
      });
      setResult(res);
    } catch (err: any) {
      alert(err?.message || 'Kit calculation failed');
    }
  };

  if (isLoading) return <LoadingSpinner />;

  return (
    <div className="space-y-6 max-w-3xl mx-auto">
      <div>
        <h1 className="text-2xl font-bold">Winter Kits</h1>
        <p className="text-sm text-gray-400 mt-1">
          Evaluate how many complete template kits can be built from available inventory
        </p>
      </div>

      <div className="card space-y-4">
        <h3 className="font-semibold flex items-center gap-2">
          <Layers className="w-4 h-4 text-glacier" /> Feasibility check
        </h3>

        <label className="block text-xs text-gray-400">
          Template
          <select
            className="input-field mt-1 text-sm"
            value={templateId}
            onChange={(e) => setTemplateId(e.target.value)}
          >
            {list.map((t: any) => (
              <option key={t.template_id} value={t.template_id}>
                {t.name} ({t.beneficiary_group || 'any'})
              </option>
            ))}
          </select>
        </label>

        {templateId && (
          <div className="rounded-lg bg-navy border border-gray-700 p-3 text-sm text-gray-400">
            <p className="text-gray-300 font-medium mb-1">Includes</p>
            <ul className="list-disc list-inside">
              {(list.find((t: any) => t.template_id === templateId)?.items || []).map(
                (i: any, idx: number) => (
                  <li key={idx}>
                    {i.quantity}× {i.category?.replace('_', ' ')}
                  </li>
                ),
              )}
            </ul>
          </div>
        )}

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <label className="block text-xs text-gray-400">
            Beneficiary filter (optional)
            <select
              className="input-field mt-1 text-sm"
              value={beneficiary}
              onChange={(e) => setBeneficiary(e.target.value)}
            >
              <option value="">Any stock</option>
              <option value="adult">Adult</option>
              <option value="child">Child</option>
              <option value="elderly">Elderly</option>
            </select>
          </label>
          <label className="block text-xs text-gray-400">
            Size filter (optional)
            <select className="input-field mt-1 text-sm" value={size} onChange={(e) => setSize(e.target.value)}>
              <option value="">Any / one_size</option>
              {['one_size', 's', 'm', 'l', 'xl', 'child_s', 'child_m', 'child_l'].map((s) => (
                <option key={s} value={s}>
                  {s}
                </option>
              ))}
            </select>
          </label>
        </div>

        <div className="flex flex-wrap gap-2">
          <button className="btn-primary" onClick={handleEvaluate} disabled={calcMutation.isPending || !templateId}>
            {calcMutation.isPending ? 'Calculating…' : 'Evaluate selected kit'}
          </button>
          <button className="btn-secondary" onClick={handleEvaluateAll} disabled={calcMutation.isPending}>
            Evaluate all templates
          </button>
        </div>
      </div>

      {result && (
        <div className="card space-y-4">
          <div className="flex items-center justify-between gap-3 flex-wrap">
            <h3 className="font-semibold flex items-center gap-2">
              <Package className="w-4 h-4 text-teal" /> Results
            </h3>
            <span className="badge badge-success">
              Total kits possible: {result.total_kits_possible ?? 0}
            </span>
          </div>

          {(result.feasibility || []).length === 0 ? (
            <p className="text-sm text-gray-500">No matching templates / inventory.</p>
          ) : (
            <div className="space-y-3">
              {result.feasibility.map((f: any) => (
                <div key={f.template_id} className="rounded-lg border border-gray-700 bg-navy p-3">
                  <div className="flex items-start justify-between gap-2 flex-wrap">
                    <div>
                      <p className="font-medium text-gray-200">{f.template_name}</p>
                      <p className="text-xs text-gray-500 font-mono">{f.template_id}</p>
                    </div>
                    <p className="text-2xl font-bold text-glacier">{f.max_complete_kits}</p>
                  </div>
                  {f.limiting_item && (
                    <p className="text-xs text-warning mt-2 flex items-center gap-1">
                      <AlertTriangle className="w-3 h-3" />
                      Limiting item: {f.limiting_item}
                    </p>
                  )}
                  {f.items_available && (
                    <div className="mt-2 flex flex-wrap gap-2">
                      {Object.entries(f.items_available).map(([cat, qty]) => (
                        <span key={cat} className="badge badge-neutral">
                          {cat}: {qty as number} avail
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
