import { Truck, CheckCircle } from 'lucide-react';
import { useAssignments, useConfirmDelivery } from '../hooks/useApi';
import { useAuthStore } from '../stores/authStore';
import { canConfirmDelivery } from '../lib/roles';
import LoadingSpinner from '../components/common/LoadingSpinner';
import EmptyState from '../components/common/EmptyState';
import { statusColor, formatDate } from '../lib/utils';

export default function Assignments() {
  const { data, isLoading } = useAssignments();
  const confirmMutation = useConfirmDelivery();
  const role = useAuthStore((s) => s.user?.role);
  const showConfirm = canConfirmDelivery(role);

  if (isLoading) return <LoadingSpinner />;
  const assignments = data?.items || [];

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Assignments</h1>
      <p className="text-sm text-gray-400">Track all delivery assignments</p>

      {assignments.length === 0 ? (
        <EmptyState title="No assignments" message="Approve an allocation plan to create assignments." />
      ) : (
        <div className="space-y-3">
          {assignments.map((a: any) => (
            <div key={a.assignment_id} className="card">
              <div className="flex items-start justify-between">
                <div>
                  <div className="flex items-center gap-3">
                    <Truck className="w-4 h-4 text-teal" />
                    <span className="font-mono text-sm text-glacier">{a.assignment_id}</span>
                    <span className={`badge ${statusColor(a.status)}`}>{a.status}</span>
                  </div>
                  <div className="mt-2 text-sm text-gray-400 space-y-1">
                    <p>From: {a.source_organisation_id} → To: {a.destination_organisation_id}</p>
                    <p>Items: {a.items?.map((i: any) => `${i.quantity}× ${i.category}`).join(', ') || 'N/A'}</p>
                    {a.volunteer_id && <p>Volunteer: {a.volunteer_id}</p>}
                    <p className="text-xs text-gray-500">Created: {formatDate(a.created_at)}</p>
                  </div>
                </div>
                {showConfirm && a.status === 'delivered' && (
                  <button className="btn-success text-sm" onClick={() => confirmMutation.mutate(a.assignment_id)} disabled={confirmMutation.isPending}>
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
