import { useState } from 'react';
import { Truck, Hand, Package, MapPin, AlertTriangle, CheckCircle, XCircle } from 'lucide-react';
import {
  useAssignments,
  useClaimAssignment,
  usePickupAssignment,
  useDeliverAssignment,
  useCancelAssignment,
  useReportDisruption,
} from '../hooks/useApi';
import { useAuthStore } from '../stores/authStore';
import LoadingSpinner from '../components/common/LoadingSpinner';
import EmptyState from '../components/common/EmptyState';
import { statusColor } from '../lib/utils';

export default function Volunteer() {
  const { user } = useAuthStore();
  const { data: allData, isLoading: loadingAll } = useAssignments();
  const claimMutation = useClaimAssignment();
  const pickupMutation = usePickupAssignment();
  const deliverMutation = useDeliverAssignment();
  const cancelMutation = useCancelAssignment();
  const disruptMutation = useReportDisruption();
  const [tab, setTab] = useState<'open' | 'my'>('open');
  const [disruptId, setDisruptId] = useState<string | null>(null);
  const [disruptReason, setDisruptReason] = useState('');
  const [actionError, setActionError] = useState<string | null>(null);

  if (loadingAll) return <LoadingSpinner />;

  const all = allData?.items || [];
  const openAssignments = all.filter((a: any) => a.status === 'open');
  const myAssignments = all.filter((a: any) => a.volunteer_id === user?.user_id);
  const shown = tab === 'open' ? openAssignments : myAssignments;

  const errMsg = (err: any, fallback: string) =>
    err?.message || err?.error?.message || fallback;

  const handleClaim = (id: string) => {
    setActionError(null);
    claimMutation.mutate(id, {
      onSuccess: () => setTab('my'),
      onError: (err: any) =>
        setActionError(
          errMsg(err, 'Could not claim — this assignment may already be taken. Refresh and try another.'),
        ),
    });
  };

  const handlePickup = (id: string) => {
    setActionError(null);
    pickupMutation.mutate(id, {
      onError: (err: any) => setActionError(errMsg(err, 'Pickup failed')),
    });
  };

  const handleDeliver = (id: string) => {
    setActionError(null);
    deliverMutation.mutate(id, {
      onError: (err: any) => setActionError(errMsg(err, 'Deliver failed')),
    });
  };

  const handleCancel = (id: string) => {
    if (!window.confirm('Cancel this claimed assignment? Stock will return to available.')) return;
    setActionError(null);
    cancelMutation.mutate(id, {
      onError: (err: any) => setActionError(errMsg(err, 'Cancel failed')),
    });
  };

  const submitDisruption = (id: string) => {
    const reason = disruptReason.trim();
    if (!reason) return;
    setActionError(null);
    disruptMutation.mutate(
      { id, reason },
      {
        onSuccess: () => {
          setDisruptId(null);
          setDisruptReason('');
        },
        onError: (err: any) => setActionError(errMsg(err, 'Could not report disruption')),
      },
    );
  };

  return (
    <div className="space-y-6 max-w-2xl mx-auto">
      <div className="text-center">
        <h1 className="text-2xl font-bold">Volunteer Portal</h1>
        <p className="text-sm text-gray-400 mt-1">
          Claim open runs → pickup at centre → deliver → NGO confirms receipt
        </p>
      </div>

      <div className="flex gap-2 justify-center">
        <button
          className={`px-4 py-2 rounded-lg text-sm font-medium transition ${tab === 'open' ? 'bg-glacier text-navy' : 'bg-navy-light text-gray-400'}`}
          onClick={() => setTab('open')}
        >
          Open ({openAssignments.length})
        </button>
        <button
          className={`px-4 py-2 rounded-lg text-sm font-medium transition ${tab === 'my' ? 'bg-glacier text-navy' : 'bg-navy-light text-gray-400'}`}
          onClick={() => setTab('my')}
        >
          My Tasks ({myAssignments.length})
        </button>
      </div>

      {actionError && (
        <div className="rounded-lg border border-critical/40 bg-critical/10 px-3 py-2 text-sm text-critical">
          {actionError}
          <button className="ml-2 text-xs underline" onClick={() => setActionError(null)}>
            dismiss
          </button>
        </div>
      )}

      {shown.length === 0 ? (
        <EmptyState title={tab === 'open' ? 'No open assignments' : 'No tasks assigned'} />
      ) : (
        <div className="space-y-3">
          {shown.map((a: any) => (
            <div key={a.assignment_id} className="card">
              <div className="flex items-center gap-2 mb-3 flex-wrap">
                <Truck className="w-4 h-4 text-teal" />
                <span className="font-mono text-xs text-glacier">{a.assignment_id}</span>
                <span className={`badge ${statusColor(a.status)}`}>{a.status}</span>
              </div>

              <div className="space-y-2 text-sm">
                <div className="flex items-center gap-2 text-gray-400">
                  <MapPin className="w-3 h-3" />
                  {a.source_organisation_id} → {a.destination_organisation_id}
                </div>
                <div className="flex items-center gap-2 text-gray-400">
                  <Package className="w-3 h-3" />
                  {a.items?.map((i: any) => `${i.quantity}× ${i.category}`).join(', ')}
                </div>
              </div>

              <div className="mt-3 flex flex-wrap gap-2">
                {a.status === 'open' && (
                  <button
                    className="btn-primary text-sm"
                    onClick={() => handleClaim(a.assignment_id)}
                    disabled={claimMutation.isPending}
                  >
                    <Hand className="w-3 h-3 mr-1 inline" />
                    {claimMutation.isPending ? 'Claiming…' : 'Claim'}
                  </button>
                )}

                {a.status === 'claimed' && a.volunteer_id === user?.user_id && (
                  <>
                    <button
                      className="btn-primary text-sm"
                      onClick={() => handlePickup(a.assignment_id)}
                      disabled={pickupMutation.isPending}
                    >
                      <Package className="w-3 h-3 mr-1 inline" /> Confirm Pickup
                    </button>
                    <button
                      className="btn-secondary text-sm"
                      onClick={() => handleCancel(a.assignment_id)}
                      disabled={cancelMutation.isPending}
                    >
                      <XCircle className="w-3 h-3 mr-1 inline" /> Cancel
                    </button>
                    <button
                      className="text-sm px-3 py-2 rounded-lg border border-amber-500/40 text-amber-300 hover:bg-amber-500/10"
                      onClick={() => {
                        setDisruptId(a.assignment_id);
                        setDisruptReason('');
                        setActionError(null);
                      }}
                    >
                      <AlertTriangle className="w-3 h-3 mr-1 inline" /> Report Disruption
                    </button>
                  </>
                )}

                {a.status === 'picked_up' && a.volunteer_id === user?.user_id && (
                  <>
                    <button
                      className="btn-success text-sm"
                      onClick={() => handleDeliver(a.assignment_id)}
                      disabled={deliverMutation.isPending}
                    >
                      <CheckCircle className="w-3 h-3 mr-1 inline" /> Mark Delivered
                    </button>
                    <button
                      className="text-sm px-3 py-2 rounded-lg border border-amber-500/40 text-amber-300 hover:bg-amber-500/10"
                      onClick={() => {
                        setDisruptId(a.assignment_id);
                        setDisruptReason('');
                        setActionError(null);
                      }}
                    >
                      <AlertTriangle className="w-3 h-3 mr-1 inline" /> Report Disruption
                    </button>
                  </>
                )}

                {a.status === 'delivered' && a.volunteer_id === user?.user_id && (
                  <p className="text-xs text-success">Delivered — waiting for NGO Confirm Receipt</p>
                )}
                {a.status === 'receipt_confirmed' && a.volunteer_id === user?.user_id && (
                  <p className="text-xs text-success">Receipt confirmed — run complete</p>
                )}
                {a.status === 'disrupted' && a.volunteer_id === user?.user_id && (
                  <p className="text-xs text-warning">Disrupted — inventory released</p>
                )}
              </div>

              {disruptId === a.assignment_id && (
                <div className="mt-3 space-y-2 border-t border-white/10 pt-3">
                  <label className="text-xs text-gray-400">Disruption reason</label>
                  <textarea
                    className="input-field w-full min-h-[80px] text-sm"
                    placeholder="Road blocked by snowfall / vehicle issue / destination unreachable..."
                    value={disruptReason}
                    onChange={(e) => setDisruptReason(e.target.value)}
                    spellCheck={false}
                    autoCorrect="off"
                    autoCapitalize="off"
                  />
                  <div className="flex gap-2">
                    <button
                      className="btn-primary text-sm"
                      disabled={!disruptReason.trim() || disruptMutation.isPending}
                      onClick={() => submitDisruption(a.assignment_id)}
                    >
                      {disruptMutation.isPending ? 'Submitting…' : 'Submit Disruption'}
                    </button>
                    <button
                      className="btn-secondary text-sm"
                      onClick={() => {
                        setDisruptId(null);
                        setDisruptReason('');
                      }}
                    >
                      Dismiss
                    </button>
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
