import { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { Calculator, Check, X, Brain, AlertTriangle, BookOpen } from 'lucide-react';
import {
  useAllocations,
  useGenerateAllocation,
  useApproveAllocation,
  useRejectAllocation,
  useExplainAllocation,
} from '../hooks/useApi';
import LoadingSpinner from '../components/common/LoadingSpinner';
import EmptyState from '../components/common/EmptyState';
import { statusColor, formatDate } from '../lib/utils';

export default function Planner() {
  const { data, isLoading } = useAllocations();
  const generateMutation = useGenerateAllocation();
  const approveMutation = useApproveAllocation();
  const rejectMutation = useRejectAllocation();
  const explainMutation = useExplainAllocation();
  const [algorithm, setAlgorithm] = useState('cp_sat');
  const [explanation, setExplanation] = useState<any>(null);
  const [showRejected, setShowRejected] = useState(false);

  const plans = useMemo(() => {
    const items = data?.items || [];
    if (showRejected) return items;
    return items.filter((p: any) => p.status !== 'rejected');
  }, [data, showRejected]);

  if (isLoading) return <LoadingSpinner />;

  const handleGenerate = async () => {
    setExplanation(null);
    try {
      await generateMutation.mutateAsync({ algorithm });
    } catch (err: any) {
      alert(err.message || 'Generation failed — need confirmed requests + available inventory');
    }
  };

  const handleExplain = async (planId: string) => {
    try {
      const result = (await explainMutation.mutateAsync(planId)) as Record<string, unknown>;
      setExplanation({ ...result, plan_id: planId });
    } catch (err: any) {
      alert(err.message);
    }
  };

  const handleReject = (planId: string) => {
    if (!window.confirm('Reject this plan? You can Generate a new one afterwards.')) return;
    setExplanation(null);
    rejectMutation.mutate(planId, {
      onError: (err: any) => alert(err?.message || 'Reject failed'),
    });
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between gap-3 flex-wrap">
        <div>
          <h1 className="text-2xl font-bold">Allocation Planner</h1>
          <p className="text-sm text-gray-400 mt-1">
            From confirmed requests + available inventory → reserve stock & create assignments
          </p>
        </div>
        <div className="flex items-center gap-3 flex-wrap">
          <Link to="/knowledge" className="btn-secondary text-sm inline-flex items-center gap-1">
            <BookOpen className="w-3.5 h-3.5" /> Knowledge
          </Link>
          <select className="input-field w-auto" value={algorithm} onChange={(e) => setAlgorithm(e.target.value)}>
            <option value="cp_sat">CP-SAT Optimizer</option>
            <option value="greedy">Greedy Algorithm</option>
          </select>
          <button
            className="btn-primary flex items-center gap-2"
            onClick={handleGenerate}
            disabled={generateMutation.isPending}
          >
            <Calculator className="w-4 h-4" />
            {generateMutation.isPending ? 'Generating…' : 'Generate Plan'}
          </button>
        </div>
      </div>

      <label className="flex items-center gap-2 text-xs text-gray-500 cursor-pointer w-fit">
        <input type="checkbox" checked={showRejected} onChange={(e) => setShowRejected(e.target.checked)} />
        Show rejected plans
      </label>

      {plans.length === 0 ? (
        <EmptyState
          title="No allocation plans"
          message="Confirm NGO requests first, ensure inventory is available, then Generate Plan."
        />
      ) : (
        <div className="space-y-4">
          {plans.map((plan: any) => (
            <div key={plan.plan_id} className="card">
              <div className="flex items-start justify-between mb-4 gap-3 flex-wrap">
                <div>
                  <div className="flex items-center gap-3 flex-wrap">
                    <span className="font-mono text-sm text-glacier">{plan.plan_id}</span>
                    <span className={`badge ${statusColor(plan.status)}`}>{plan.status}</span>
                    <span className="badge badge-info">{plan.algorithm}</span>
                    <span className="badge badge-neutral">{plan.solver_status}</span>
                  </div>
                  <p className="text-xs text-gray-500 mt-1">{formatDate(plan.created_at)}</p>
                </div>
                {plan.status === 'pending_approval' && (
                  <div className="flex gap-2 flex-wrap">
                    <button
                      className="btn-success text-sm flex items-center gap-1"
                      onClick={() => approveMutation.mutate(plan.plan_id)}
                      disabled={approveMutation.isPending}
                    >
                      <Check className="w-3 h-3" /> Approve
                    </button>
                    <button
                      className="btn-danger text-sm flex items-center gap-1"
                      onClick={() => handleReject(plan.plan_id)}
                      disabled={rejectMutation.isPending}
                    >
                      <X className="w-3 h-3" /> Reject
                    </button>
                    <button
                      className="btn-secondary text-sm flex items-center gap-1"
                      onClick={() => handleExplain(plan.plan_id)}
                      disabled={explainMutation.isPending}
                    >
                      <Brain className="w-3 h-3" />
                      {explainMutation.isPending ? 'Explaining…' : 'Explain'}
                    </button>
                  </div>
                )}
                {plan.status === 'approved' && (
                  <button
                    className="btn-secondary text-sm flex items-center gap-1"
                    onClick={() => handleExplain(plan.plan_id)}
                    disabled={explainMutation.isPending}
                  >
                    <Brain className="w-3 h-3" /> Explain
                  </button>
                )}
              </div>

              <div className="grid grid-cols-3 gap-4 mb-4">
                <div className="bg-navy rounded-lg p-3 text-center">
                  <p className="text-2xl font-bold text-success">{plan.allocations?.length || 0}</p>
                  <p className="text-xs text-gray-400">Allocations</p>
                </div>
                <div className="bg-navy rounded-lg p-3 text-center">
                  <p className="text-2xl font-bold text-warning">{plan.shortages?.length || 0}</p>
                  <p className="text-xs text-gray-400">Shortages</p>
                </div>
                <div className="bg-navy rounded-lg p-3 text-center">
                  <p className="text-2xl font-bold text-glacier">
                    {plan.objective_metrics?.total_allocated ||
                      plan.allocations?.reduce((s: number, a: any) => s + (a.quantity || 0), 0) ||
                      0}
                  </p>
                  <p className="text-xs text-gray-400">Items Allocated</p>
                </div>
              </div>

              {plan.allocations?.length > 0 && (
                <div className="mb-3 overflow-x-auto">
                  <h4 className="text-sm font-medium text-gray-300 mb-2">Allocation lines</h4>
                  <table className="w-full text-xs">
                    <thead>
                      <tr className="border-b border-gray-700 text-gray-500">
                        <th className="text-left py-1.5 px-2">Category</th>
                        <th className="text-right py-1.5 px-2">Qty</th>
                        <th className="text-left py-1.5 px-2">Request</th>
                        <th className="text-left py-1.5 px-2">Pickup centre / location</th>
                        <th className="text-left py-1.5 px-2">Inventory</th>
                        <th className="text-left py-1.5 px-2">Group</th>
                      </tr>
                    </thead>
                    <tbody>
                      {plan.allocations.map((a: any, i: number) => (
                        <tr key={i} className="border-b border-gray-800">
                          <td className="py-1.5 px-2 capitalize">{a.category?.replace('_', ' ')}</td>
                          <td className="py-1.5 px-2 text-right font-medium text-glacier">{a.quantity}</td>
                          <td className="py-1.5 px-2 font-mono text-gray-400">{a.request_id}</td>
                          <td className="py-1.5 px-2 text-gray-200">
                            <p className="font-medium text-white">
                              {a.centre_name || a.organisation_id || '—'}
                            </p>
                            <p className="text-gray-400 mt-0.5">
                              {a.location_name || 'Location not set'}
                            </p>
                          </td>
                          <td className="py-1.5 px-2 font-mono text-gray-500">{a.inventory_id}</td>
                          <td className="py-1.5 px-2 text-gray-400">{a.beneficiary_group || a.size || '—'}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}

              {plan.shortages?.length > 0 && (
                <div className="mb-3">
                  <h4 className="text-sm font-medium text-warning flex items-center gap-1 mb-2">
                    <AlertTriangle className="w-3 h-3" /> Shortages
                  </h4>
                  <div className="flex flex-wrap gap-2">
                    {plan.shortages.map((s: any, i: number) => (
                      <span key={i} className="badge badge-critical">
                        {s.category}: {s.deficit} short
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {explanation?.plan_id === plan.plan_id && (
                <div className="mt-3 rounded-lg border border-glacier/30 bg-glacier/5 p-3 space-y-2 text-sm">
                  <h4 className="font-medium text-glacier flex items-center gap-2">
                    <Brain className="w-4 h-4" /> AI Explanation
                  </h4>
                  <div>
                    <strong className="text-gray-300">Summary:</strong>
                    <p className="text-gray-400 mt-0.5">{explanation.summary}</p>
                  </div>
                  <div>
                    <strong className="text-gray-300">Priority:</strong>
                    <p className="text-gray-400 mt-0.5">{explanation.priority_reasoning}</p>
                  </div>
                  <div>
                    <strong className="text-gray-300">Shortages:</strong>
                    <p className="text-gray-400 mt-0.5">{explanation.shortage_explanation}</p>
                  </div>
                  <div>
                    <strong className="text-gray-300">Weather impact:</strong>
                    <p className="text-gray-400 mt-0.5">{explanation.weather_impact}</p>
                  </div>
                  {explanation.recommendations?.length > 0 && (
                    <ul className="list-disc list-inside text-gray-400">
                      {explanation.recommendations.map((r: string, i: number) => (
                        <li key={i}>{r}</li>
                      ))}
                    </ul>
                  )}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
