import { InboxIcon } from 'lucide-react';

export default function EmptyState({ title = 'No data', message = 'Nothing to display yet.' }: { title?: string; message?: string }) {
  return (
    <div className="flex flex-col items-center justify-center py-16 text-center">
      <InboxIcon className="w-12 h-12 text-gray-600 mb-4" />
      <h3 className="text-lg font-medium text-gray-300">{title}</h3>
      <p className="text-sm text-gray-500 mt-1">{message}</p>
    </div>
  );
}
