import { RefreshCw, Check, X, AlertTriangle } from 'lucide-react';
import { useReplanning, useGenerateReplanning } from '../hooks/useApi';
import LoadingSpinner from '../components/common/LoadingSpinner';
import EmptyState from '../components/common/EmptyState';
import { statusColor, formatDate } from '../lib/utils';
import api from '../lib/api';
import { useMutation, useQueryClient } from '@tanstack/react-query';

export default function Replanning() {
  const { data, isLoading } = useReplanning();
  const generateMutation = useGenerateReplanning();
  const qc = useQueryClient();

  const approveMutation = useMutation({
    mutationFn: (id: string) => api.post(`/replanning/${id}/approve`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['replanning'] }),
  });
  const rejectMutation = useMutation({
    mutationFn: (id: string) => api.post(`/replanning/${id}/reject`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['replanning'] }),
  });

  if (isLoading) return <LoadingSpinner />;
  const proposals = data?.items || [];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Weather Replanning</h1>
          <p className="text-sm text-gray-400 mt-1">Review and approve weather-aware replanning proposals</p>
        </div>
        <button className="btn-primary flex items-center gap-2" onClick={() => generateMutation.mutate()} disabled={generateMutation.isPending}>
          <RefreshCw className="w-4 h-4" />
          {generateMutation.isPending ? 'Generating...' : 'Generate Proposal'}
        </button>
      </div>

      {proposals.length === 0 ? (
        <EmptyState title="No replanning proposals" message="Simulate severe weather and generate a proposal." />
      ) : (
        <div className="space-y-4">
          {proposals.map((p: any) => (
            <div key={p.proposal_id} className="card">
              <div className="flex items-start justify-between mb-3">
                <div>
                  <div className="flex items-center gap-3">
                    <AlertTriangle className="w-4 h-4 text-warning" />
                    <span className="font-mono text-sm text-glacier">{p.proposal_id}</span>
                    <span className={`badge ${statusColor(p.status)}`}>{p.status}</span>
                  </div>
                  <p className="text-sm text-gray-400 mt-2">{p.reason}</p>
                  <p className="text-xs text-gray-500 mt-1">Affected: {p.affected_assignment_ids?.length || 0} assignments</p>
                  <p className="text-xs text-gray-500">Created: {formatDate(p.created_at)}</p>
                </div>
                {p.status === 'pending' && (
                  <div className="flex gap-2">
                    <button className="btn-success text-sm" onClick={() => approveMutation.mutate(p.proposal_id)}>
                      <Check className="w-3 h-3 mr-1 inline" /> Approve
                    </button>
                    <button className="btn-danger text-sm" onClick={() => rejectMutation.mutate(p.proposal_id)}>
                      <X className="w-3 h-3 mr-1 inline" /> Reject
                    </button>
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
