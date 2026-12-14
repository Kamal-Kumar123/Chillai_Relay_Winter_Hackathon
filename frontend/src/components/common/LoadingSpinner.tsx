import { Loader2 } from 'lucide-react';

export default function LoadingSpinner({ text = 'Loading...' }: { text?: string }) {
  return (
    <div className="flex items-center justify-center py-12">
      <Loader2 className="w-8 h-8 text-glacier animate-spin" />
      <span className="ml-3 text-gray-400">{text}</span>
    </div>
  );
}
