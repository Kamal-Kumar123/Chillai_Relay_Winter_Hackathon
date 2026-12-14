import { Bell, Menu } from 'lucide-react';
import { Link } from 'react-router-dom';
import { useNotifications } from '../../hooks/useApi';

export default function Header() {
  const { data: notifs } = useNotifications();
  const unread = notifs?.items?.filter((n: any) => n.status === 'unread').length || 0;

  return (
    <header className="h-14 bg-navy-dark border-b border-gray-800 flex items-center justify-between px-6 sticky top-0 z-30">
      <div className="flex items-center gap-4">
        <h2 className="text-sm font-medium text-gray-400">Operations Dashboard</h2>
      </div>
      <div className="flex items-center gap-4">
        <Link to="/notifications" className="relative text-gray-400 hover:text-glacier transition-colors">
          <Bell className="w-5 h-5" />
          {unread > 0 && (
            <span className="absolute -top-1 -right-1 w-4 h-4 bg-critical rounded-full text-[10px] flex items-center justify-center text-white font-bold">
              {unread}
            </span>
          )}
        </Link>
      </div>
    </header>
  );
}
