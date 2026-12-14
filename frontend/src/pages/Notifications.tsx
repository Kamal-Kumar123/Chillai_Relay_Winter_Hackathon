import { Bell, Check } from 'lucide-react';
import { useNotifications } from '../hooks/useApi';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import api from '../lib/api';
import LoadingSpinner from '../components/common/LoadingSpinner';
import EmptyState from '../components/common/EmptyState';
import { formatDate } from '../lib/utils';

export default function Notifications() {
  const { data, isLoading } = useNotifications();
  const qc = useQueryClient();
  const markMutation = useMutation({
    mutationFn: (id: string) => api.patch(`/notifications/${id}/read`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['notifications'] }),
  });

  if (isLoading) return <LoadingSpinner />;
  const items = data?.items || [];

  return (
    <div className="space-y-6 max-w-2xl mx-auto">
      <h1 className="text-2xl font-bold">Notifications</h1>

      {items.length === 0 ? (
        <EmptyState title="No notifications" message="You'll see notifications here when events occur." />
      ) : (
        <div className="space-y-3">
          {items.map((n: any) => (
            <div key={n.notification_id} className={`card flex items-start gap-4 ${n.status === 'unread' ? 'border-glacier/30' : 'opacity-70'}`}>
              <Bell className={`w-5 h-5 mt-0.5 flex-shrink-0 ${n.status === 'unread' ? 'text-glacier' : 'text-gray-500'}`} />
              <div className="flex-1">
                <p className="text-sm">{n.message}</p>
                <p className="text-xs text-gray-500 mt-1">{n.type} • {formatDate(n.created_at)}</p>
              </div>
              {n.status === 'unread' && (
                <button className="text-xs text-glacier hover:underline flex-shrink-0" onClick={() => markMutation.mutate(n.notification_id)}>
                  <Check className="w-3 h-3 inline mr-1" />Mark read
                </button>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
