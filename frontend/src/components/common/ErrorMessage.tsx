import { AlertTriangle } from 'lucide-react';

export default function ErrorMessage({ error, retry }: { error: Error | string; retry?: () => void }) {
  const message = typeof error === 'string' ? error : error.message;
  return (
    <div className="bg-critical/10 border border-critical/30 rounded-lg p-4 flex items-start gap-3">
      <AlertTriangle className="w-5 h-5 text-critical mt-0.5 flex-shrink-0" />
      <div>
        <p className="text-sm text-critical font-medium">Error</p>
        <p className="text-sm text-gray-300 mt-1">{message}</p>
        {retry && <button onClick={retry} className="text-sm text-glacier hover:underline mt-2">Try again</button>}
      </div>
    </div>
  );
}
