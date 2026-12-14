import { useState } from 'react';
import { Calculator, Check, X, Brain, TrendingUp, AlertTriangle } from 'lucide-react';
import { useAllocations, useGenerateAllocation, useApproveAllocation, useRejectAllocation, useExplainAllocation } from '../hooks/useApi';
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

  if (isLoading) return <LoadingSpinner />;
  const plans = data?.items || [];

  const handleGenerate = async () => {
    try {
      await generateMutation.mutateAsync({ algorithm });
    } catch (err: any) {
      alert(err.message || 'Generation failed');
    }
  };

  const handleExplain = async (planId: string) => {
    try {
      const result = await explainMutation.mutateAsync(planId);
      setExplanation(result);
    } catch (err: any) {
      alert(err.message);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Allocation Planner</h1>
          <p className="text-sm text-gray-400 mt-1">Generate and manage resource allocation plans</p>
        </div>
        <div className="flex items-center gap-3">
          <select className="input-field w-auto" value={algorithm} onChange={(e) => setAlgorithm(e.target.value)}>
            <option value="cp_sat">CP-SAT Optimizer</option>
            <option value="greedy">Greedy Algorithm</option>
          </select>
          <button className="btn-primary flex items-center gap-2" onClick={handleGenerate} disabled={generateMutation.isPending}>
            <Calculator className="w-4 h-4" />
            {generateMutation.isPending ? 'Generating...' : 'Generate Plan'}
          </button>
        </div>
      </div>

      {plans.length === 0 ? (
        <EmptyState title="No allocation plans" message="Generate an allocation plan from confirmed requests." />
      ) : (
        <div className="space-y-4">
          {plans.map((plan: any) => (
            <div key={plan.plan_id} className="card">
              <div className="flex items-start justify-between mb-4">
                <div>
                  <div className="flex items-center gap-3">
                    <span className="font-mono text-sm text-glacier">{plan.plan_id}</span>
                    <span className={`badge ${statusColor(plan.status)}`}>{plan.status}</span>
                    <span className="badge badge-info">{plan.algorithm}</span>
                    <span className="badge badge-neutral">{plan.solver_status}</span>
                  </div>
                  <p className="text-xs text-gray-500 mt-1">{formatDate(plan.created_at)}</p>
                </div>
                {plan.status === 'pending_approval' && (
                  <div className="flex gap-2">
                    <button className="btn-success text-sm flex items-center gap-1" onClick={() => approveMutation.mutate(plan.plan_id)} disabled={approveMutation.isPending}>
                      <Check className="w-3 h-3" /> Approve
                    </button>
                    <button className="btn-danger text-sm flex items-center gap-1" onClick={() => rejectMutation.mutate(plan.plan_id)} disabled={rejectMutation.isPending}>
                      <X className="w-3 h-3" /> Reject
                    </button>
                    <button className="btn-secondary text-sm flex items-center gap-1" onClick={() => handleExplain(plan.plan_id)} disabled={explainMutation.isPending}>
                      <Brain className="w-3 h-3" /> Explain
                    </button>
                  </div>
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
                    {plan.objective_metrics?.total_allocated || plan.allocations?.reduce((s: number, a: any) => s + (a.quantity || 0), 0) || 0}
                  </p>
                  <p className="text-xs text-gray-400">Items Allocated</p>
                </div>
              </div>

              {plan.shortages?.length > 0 && (
                <div className="mb-3">
                  <h4 className="text-sm font-medium text-warning flex items-center gap-1 mb-2"><AlertTriangle className="w-3 h-3" /> Shortages</h4>
                  <div className="flex flex-wrap gap-2">
                    {plan.shortages.map((s: any, i: number) => (
                      <span key={i} className="badge badge-critical">{s.category}: {s.deficit} short</span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {explanation && (
        <div className="card border-glacier/30">
          <h3 className="font-semibold mb-3 flex items-center gap-2"><Brain className="w-4 h-4 text-glacier" /> AI Explanation</h3>
          <div className="space-y-3 text-sm">
            <div><strong className="text-gray-300">Summary:</strong><p className="text-gray-400 mt-1">{explanation.summary}</p></div>
            <div><strong className="text-gray-300">Priority Reasoning:</strong><p className="text-gray-400 mt-1">{explanation.priority_reasoning}</p></div>
            <div><strong className="text-gray-300">Shortages:</strong><p className="text-gray-400 mt-1">{explanation.shortage_explanation}</p></div>
            <div><strong className="text-gray-300">Weather Impact:</strong><p className="text-gray-400 mt-1">{explanation.weather_impact}</p></div>
          </div>
        </div>
      )}
    </div>
  );
}
