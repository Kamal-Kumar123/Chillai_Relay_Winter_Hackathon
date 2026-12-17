import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Plus, FileText, Brain } from 'lucide-react';
import { useRequests, useConfirmRequest } from '../hooks/useApi';
import { useAuthStore } from '../stores/authStore';
import { canCreateRequest } from '../lib/roles';
import LoadingSpinner from '../components/common/LoadingSpinner';
import EmptyState from '../components/common/EmptyState';
import { statusColor, formatDate } from '../lib/utils';

export default function Requests() {
  const [statusFilter, setStatusFilter] = useState('');
  const { data, isLoading } = useRequests(statusFilter || undefined);
  const confirmMutation = useConfirmRequest();
  const role = useAuthStore((s) => s.user?.role);
  const showCreate = canCreateRequest(role);

  if (isLoading) return <LoadingSpinner />;

  const requests = data?.items || [];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Relief Requests</h1>
          <p className="text-sm text-gray-400 mt-1">Manage and track relief requests from shelters</p>
        </div>
        {showCreate && (
          <Link to="/requests/new" className="btn-primary flex items-center gap-2">
            <Plus className="w-4 h-4" /> New Request
          </Link>
        )}
      </div>

      <div className="flex gap-4">
        <select className="input-field w-auto" value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
          <option value="">All Status</option>
          <option value="draft">Draft</option>
          <option value="pending_confirmation">Pending</option>
          <option value="confirmed">Confirmed</option>
          <option value="partially_allocated">Partially Allocated</option>
          <option value="fulfilled">Fulfilled</option>
        </select>
      </div>

      {requests.length === 0 ? (
        <EmptyState title="No requests" message="Create a new relief request to get started." />
      ) : (
        <div className="space-y-4">
          {requests.map((req: any) => (
            <div key={req.request_id} className="card">
              <div className="flex items-start justify-between">
                <div>
                  <div className="flex items-center gap-3">
                    <FileText className="w-4 h-4 text-glacier" />
                    <span className="font-mono text-sm text-glacier">{req.request_id}</span>
                    <span className={`badge ${statusColor(req.status)}`}>{req.status}</span>
                  </div>
                  <p className="text-sm text-gray-400 mt-2">Organisation: {req.organisation_id}</p>
                  {req.original_text && (
                    <p className="text-sm text-gray-300 mt-2 italic bg-navy rounded p-2">"{req.original_text}"</p>
                  )}
                  <div className="mt-2 flex flex-wrap gap-2">
                    {req.requested_items?.map((item: any, i: number) => (
                      <span key={i} className="badge badge-info">{item.quantity}× {item.category} ({item.beneficiary_group})</span>
                    ))}
                  </div>
                </div>
                <div className="text-right text-xs text-gray-500">
                  {formatDate(req.created_at)}
                  {showCreate && (req.status === 'draft' || req.status === 'pending_confirmation') && (
                    <button
                      className="block mt-2 btn-success text-xs"
                      onClick={() => confirmMutation.mutate(req.request_id)}
                      disabled={confirmMutation.isPending}
                    >
                      Confirm
                    </button>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
