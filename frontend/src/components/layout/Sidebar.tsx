import { Link, useLocation, useNavigate } from 'react-router-dom';
import { LayoutDashboard, Package, FileText, Calculator, Truck, User, Cloud, RefreshCw, BookOpen, BarChart3, Bell, Settings, Snowflake, LogOut, Layers } from 'lucide-react';
import { useAuthStore } from '../../stores/authStore';
import { navForRole } from '../../lib/roles';
import { cn } from '../../lib/utils';

const navItems = [
  { path: '/dashboard', icon: LayoutDashboard, label: 'Dashboard' },
  { path: '/inventory', icon: Package, label: 'Inventory' },
  { path: '/requests', icon: FileText, label: 'Requests' },
  { path: '/planner', icon: Calculator, label: 'Planner' },
  { path: '/assignments', icon: Truck, label: 'Assignments' },
  { path: '/volunteer', icon: User, label: 'Volunteer' },
  { path: '/weather', icon: Cloud, label: 'Weather' },
  { path: '/replanning', icon: RefreshCw, label: 'Replanning' },
  { path: '/knowledge', icon: BookOpen, label: 'Knowledge' },
  { path: '/kits', icon: Layers, label: 'Kits' },
  { path: '/analytics', icon: BarChart3, label: 'Analytics' },
  { path: '/notifications', icon: Bell, label: 'Notifications' },
  { path: '/settings', icon: Settings, label: 'Settings' },
];

export default function Sidebar() {
  const location = useLocation();
  const navigate = useNavigate();
  const { user, logout } = useAuthStore();
  const allowed = navForRole(user?.role);
  const visibleNav = navItems.filter((item) => allowed.includes(item.path));

  const handleSignOut = () => {
    logout();
    navigate('/login', { replace: true });
  };

  return (
    <aside className="w-64 bg-navy-dark border-r border-gray-800 flex flex-col h-screen sticky top-0">
      <div className="p-4 border-b border-gray-800">
        <Link to="/dashboard" className="flex items-center gap-2">
          <Snowflake className="w-8 h-8 text-glacier" />
          <div>
            <h1 className="text-lg font-bold text-glacier">Chillai Relay</h1>
            <p className="text-xs text-gray-500">Winter Relief System</p>
          </div>
        </Link>
      </div>

      <nav className="flex-1 overflow-y-auto py-4">
        {visibleNav.map(({ path, icon: Icon, label }) => (
          <Link
            key={path}
            to={path}
            className={cn(
              'flex items-center gap-3 px-4 py-2.5 mx-2 rounded-lg text-sm transition-colors',
              location.pathname.startsWith(path)
                ? 'bg-glacier/10 text-glacier font-medium'
                : 'text-gray-400 hover:text-gray-200 hover:bg-navy-light'
            )}
          >
            <Icon className="w-4 h-4" />
            {label}
          </Link>
        ))}
      </nav>

      <div className="p-4 border-t border-gray-800">
        {user && (
          <div className="mb-3">
            <p className="text-sm font-medium text-gray-300">{user.display_name}</p>
            <p className="text-xs text-gray-500 capitalize">{user.role.replace('_', ' ')}</p>
          </div>
        )}
        <button onClick={handleSignOut} className="flex items-center gap-2 text-sm text-gray-500 hover:text-critical transition-colors w-full">
          <LogOut className="w-4 h-4" /> Sign Out
        </button>
      </div>
    </aside>
  );
}
