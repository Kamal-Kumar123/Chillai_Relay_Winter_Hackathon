import { useState } from 'react';
import { Link } from 'react-router-dom';
import { RefreshCw, Check, X, AlertTriangle, Cloud } from 'lucide-react';
import {
  useReplanning,
  useGenerateReplanning,
  useApproveReplanning,
  useRejectReplanning,
  useWeather,
} from '../hooks/useApi';
import LoadingSpinner from '../components/common/LoadingSpinner';
import EmptyState from '../components/common/EmptyState';
import { statusColor, formatDate, riskColor } from '../lib/utils';

export default function Replanning() {
  const { data, isLoading } = useReplanning();
  const { data: weather } = useWeather('srinagar');
  const generateMutation = useGenerateReplanning();
  const approveMutation = useApproveReplanning();
  const rejectMutation = useRejectReplanning();
  const [banner, setBanner] = useState<string | null>(null);

  if (isLoading) return <LoadingSpinner />;
  const proposals = data?.items || [];
  const overall = String(weather?.risk_indicators?.overall_risk || '').toLowerCase();
  const highRisk = overall === 'high' || overall === 'severe';

  const handleGenerate = async () => {
    setBanner(null);
    try {
      const res: any = await generateMutation.mutateAsync();
      if (res?.status === 'no_action') {
        setBanner(res.message || 'No proposal created.');
      } else if (res?.proposal_id) {
        setBanner(`Proposal ${res.proposal_id} created — review and Approve to release stock.`);
      }
    } catch (err: any) {
      setBanner(err?.message || 'Generate failed');
    }
  };

  const handleApprove = (id: string) => {
    if (
      !window.confirm(
        'Approve? Affected open/claimed assignments will be cancelled and reserved stock released for reallocation.',
      )
    ) {
      return;
    }
    setBanner(null);
    approveMutation.mutate(id, {
      onSuccess: (res: any) => {
        const n = res?.cancelled_assignments?.length ?? 0;
        setBanner(
          n > 0
            ? `Approved — cancelled ${n} assignment(s); inventory released. Generate a new allocation plan when ready.`
            : 'Approved — no open/claimed assignments left to cancel.',
        );
      },
      onError: (err: any) => setBanner(err?.message || 'Approve failed'),
    });
  };

  const handleReject = (id: string) => {
    if (!window.confirm('Reject this proposal? Assignments stay as-is.')) return;
    setBanner(null);
    rejectMutation.mutate(id, {
      onSuccess: () => setBanner('Proposal rejected.'),
      onError: (err: any) => setBanner(err?.message || 'Reject failed'),
    });
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between gap-3 flex-wrap">
        <div>
          <h1 className="text-2xl font-bold">Weather Replanning</h1>
          <p className="text-sm text-gray-400 mt-1">
            When risk rises or a volunteer reports disruption — cancel at-risk runs and free stock
          </p>
        </div>
        <div className="flex items-center gap-2 flex-wrap">
          <Link to="/weather" className="btn-secondary text-sm inline-flex items-center gap-1">
            <Cloud className="w-3.5 h-3.5" /> Weather
          </Link>
          <button
            className="btn-primary flex items-center gap-2"
            onClick={handleGenerate}
            disabled={generateMutation.isPending}
          >
            <RefreshCw className={`w-4 h-4 ${generateMutation.isPending ? 'animate-spin' : ''}`} />
            {generateMutation.isPending ? 'Generating…' : 'Generate Proposal'}
          </button>
        </div>
      </div>

      {highRisk && (
        <div className="rounded-lg border border-critical/40 bg-critical/10 px-4 py-3 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
          <div className="flex items-start gap-2 text-sm">
            <AlertTriangle className={`w-4 h-4 mt-0.5 shrink-0 ${riskColor(overall)}`} />
            <p>
              Srinagar overall risk is <strong className="uppercase">{overall}</strong>. Generate a
              proposal to cancel open/claimed assignments and release reserved inventory.
            </p>
          </div>
          <button className="btn-danger text-sm shrink-0" onClick={handleGenerate} disabled={generateMutation.isPending}>
            Generate now
          </button>
        </div>
      )}

      {banner && (
        <div className="rounded-lg border border-glacier/30 bg-glacier/5 px-3 py-2 text-sm text-gray-300">
          {banner}
          <button className="ml-2 text-xs underline text-gray-500" onClick={() => setBanner(null)}>
            dismiss
          </button>
        </div>
      )}

      {proposals.length === 0 ? (
        <EmptyState
          title="No replanning proposals"
          message="Simulate severe snowfall on Weather (demo), or wait for a volunteer disruption — then Generate Proposal."
        />
      ) : (
        <div className="space-y-4">
          {proposals.map((p: any) => (
            <div key={p.proposal_id} className="card">
              <div className="flex items-start justify-between mb-3 gap-3 flex-wrap">
                <div className="min-w-0">
                  <div className="flex items-center gap-3 flex-wrap">
                    <AlertTriangle className="w-4 h-4 text-warning shrink-0" />
                    <span className="font-mono text-sm text-glacier">{p.proposal_id}</span>
                    <span className={`badge ${statusColor(p.status)}`}>{p.status}</span>
                    {(p.trigger || p.proposed_plan?.trigger) && (
                      <span className="badge badge-info">
                        {p.trigger || p.proposed_plan?.trigger}
                      </span>
                    )}
                  </div>
                  <p className="text-sm text-gray-300 mt-2">{p.reason}</p>
                  <p className="text-xs text-gray-500 mt-1">
                    Affected: {p.affected_assignment_ids?.length || 0} assignment(s)
                    {p.source_assignment_id ? ` · source disruption: ${p.source_assignment_id}` : ''}
                  </p>
                  {p.affected_assignment_ids?.length > 0 && (
                    <p className="text-xs text-gray-500 font-mono mt-1 break-all">
                      {p.affected_assignment_ids.join(', ')}
                    </p>
                  )}
                  <p className="text-xs text-gray-500 mt-1">Created: {formatDate(p.created_at)}</p>
                </div>
                {p.status === 'pending' && (
                  <div className="flex gap-2 shrink-0">
                    <button
                      className="btn-success text-sm"
                      onClick={() => handleApprove(p.proposal_id)}
                      disabled={approveMutation.isPending}
                    >
                      <Check className="w-3 h-3 mr-1 inline" /> Approve
                    </button>
                    <button
                      className="btn-danger text-sm"
                      onClick={() => handleReject(p.proposal_id)}
                      disabled={rejectMutation.isPending}
                    >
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
