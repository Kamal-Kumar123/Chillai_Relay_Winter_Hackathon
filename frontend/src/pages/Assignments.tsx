import { useMemo, useState } from 'react';
import { useParams } from 'react-router-dom';
import { Truck, CheckCircle, UserPlus, XCircle } from 'lucide-react';
import {
  useAssignments,
  useConfirmDelivery,
  useAvailableVolunteers,
  useAssignVolunteer,
  useCancelAssignment,
} from '../hooks/useApi';
import { useAuthStore } from '../stores/authStore';
import { canConfirmDelivery } from '../lib/roles';
import LoadingSpinner from '../components/common/LoadingSpinner';
import EmptyState from '../components/common/EmptyState';
import { statusColor, formatDate } from '../lib/utils';

export default function Assignments() {
  const { id: focusId } = useParams();
  const { data, isLoading } = useAssignments();
  const confirmMutation = useConfirmDelivery();
  const assignMutation = useAssignVolunteer();
  const cancelMutation = useCancelAssignment();
  const user = useAuthStore((s) => s.user);
  const role = user?.role;
  const orgId = user?.organisation_id;
  const isCoordinator = role === 'coordinator';
  const isNgo = role === 'ngo';
  const showConfirm = canConfirmDelivery(role);
  const { data: volunteersData } = useAvailableVolunteers(isCoordinator);
  const volunteers = volunteersData?.items || [];
  const [selected, setSelected] = useState<Record<string, string>>({});
  const [mineOnly, setMineOnly] = useState(isNgo);

  const assignments = useMemo(() => {
    const items = data?.items || [];
    if (mineOnly && isNgo && orgId) {
      return items.filter((a: any) => a.destination_organisation_id === orgId);
    }
    return items;
  }, [data, mineOnly, isNgo, orgId]);

  if (isLoading) return <LoadingSpinner />;

  const canConfirmThis = (a: any) => {
    if (!showConfirm || a.status !== 'delivered') return false;
    if (isCoordinator) return true;
    // NGO: only destination org
    return !!orgId && a.destination_organisation_id === orgId;
  };

  const handleAssign = (assignmentId: string) => {
    const volunteerId = selected[assignmentId];
    if (!volunteerId) {
      alert('Select a volunteer / driver first.');
      return;
    }
    assignMutation.mutate(
      { assignmentId, volunteerId },
      { onError: (err: any) => alert(err?.message || 'Assign failed') },
    );
  };

  const handleConfirm = (id: string) => {
    confirmMutation.mutate(id, {
      onError: (err: any) => alert(err?.message || 'Confirm receipt failed'),
    });
  };

  const handleCancel = (id: string) => {
    if (!window.confirm('Cancel this assignment? Reserved stock returns to available.')) return;
    cancelMutation.mutate(id, {
      onError: (err: any) => alert(err?.message || 'Cancel failed'),
    });
  };

  return (
    <div className="space-y-6">
      <div className="flex items-start justify-between gap-3 flex-wrap">
        <div>
          <h1 className="text-2xl font-bold">Assignments</h1>
          <p className="text-sm text-gray-400 mt-1">
            Track deliveries
            {isCoordinator ? ' — assign drivers, cancel open/claimed runs' : ''}
            {role === 'ngo' ? ' — Confirm Receipt when stock arrives' : ''}
          </p>
        </div>
        {isNgo && (
          <label className="flex items-center gap-2 text-xs text-gray-500 cursor-pointer">
            <input type="checkbox" checked={mineOnly} onChange={(e) => setMineOnly(e.target.checked)} />
            My destination only
          </label>
        )}
      </div>

      {assignments.length === 0 ? (
        <EmptyState title="No assignments" message="Approve an allocation plan to create assignments." />
      ) : (
        <div className="space-y-3">
          {assignments.map((a: any) => (
            <div
              key={a.assignment_id}
              id={a.assignment_id}
              className={`card ${focusId === a.assignment_id ? 'border-glacier/50 ring-1 ring-glacier/30' : ''}`}
            >
              <div className="flex flex-col gap-3 md:flex-row md:items-start md:justify-between">
                <div className="min-w-0 flex-1">
                  <div className="flex flex-wrap items-center gap-3">
                    <Truck className="w-4 h-4 text-teal shrink-0" />
                    <span className="font-mono text-sm text-glacier">{a.assignment_id}</span>
                    <span className={`badge ${statusColor(a.status)}`}>{a.status}</span>
                  </div>
                  <div className="mt-2 text-sm text-gray-400 space-y-1">
                    <p>
                      From: {a.source_organisation_id} → To: {a.destination_organisation_id}
                    </p>
                    <p>
                      Items:{' '}
                      {a.items?.map((i: any) => `${i.quantity}× ${i.category}`).join(', ') || 'N/A'}
                    </p>
                    {a.volunteer_id ? (
                      <p>Driver / Volunteer: {a.volunteer_id}</p>
                    ) : (
                      <p className="text-warning text-xs">No driver assigned yet</p>
                    )}
                    {a.disruption_reason && (
                      <p className="text-critical text-xs">Disruption: {a.disruption_reason}</p>
                    )}
                    <p className="text-xs text-gray-500">Created: {formatDate(a.created_at)}</p>
                  </div>

                  {isCoordinator && a.status === 'open' && (
                    <div className="mt-3 flex flex-wrap items-center gap-2">
                      <select
                        className="input-field w-full sm:w-64 text-sm"
                        value={selected[a.assignment_id] || ''}
                        onChange={(e) =>
                          setSelected((prev) => ({ ...prev, [a.assignment_id]: e.target.value }))
                        }
                      >
                        <option value="">Select volunteer / driver…</option>
                        {volunteers.map((v) => (
                          <option key={v.user_id} value={v.user_id}>
                            {v.display_name}
                            {v.email ? ` (${v.email})` : ''}
                          </option>
                        ))}
                      </select>
                      <button
                        className="btn-primary text-sm"
                        onClick={() => handleAssign(a.assignment_id)}
                        disabled={assignMutation.isPending || !selected[a.assignment_id]}
                      >
                        <UserPlus className="w-3 h-3 mr-1 inline" />
                        Assign Driver
                      </button>
                      <button
                        className="btn-secondary text-sm text-critical"
                        onClick={() => handleCancel(a.assignment_id)}
                        disabled={cancelMutation.isPending}
                      >
                        <XCircle className="w-3 h-3 mr-1 inline" /> Cancel
                      </button>
                      {volunteers.length === 0 && (
                        <p className="text-xs text-gray-500 w-full">
                          No volunteers yet — someone must sign in once with Volunteer role.
                        </p>
                      )}
                    </div>
                  )}

                  {isCoordinator && a.status === 'claimed' && (
                    <div className="mt-3">
                      <button
                        className="btn-secondary text-sm text-critical"
                        onClick={() => handleCancel(a.assignment_id)}
                        disabled={cancelMutation.isPending}
                      >
                        <XCircle className="w-3 h-3 mr-1 inline" /> Cancel Assignment
                      </button>
                    </div>
                  )}
                </div>

                {canConfirmThis(a) && (
                  <button
                    className="btn-success text-sm shrink-0"
                    onClick={() => handleConfirm(a.assignment_id)}
                    disabled={confirmMutation.isPending}
                  >
                    <CheckCircle className="w-3 h-3 mr-1 inline" /> Confirm Receipt
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
