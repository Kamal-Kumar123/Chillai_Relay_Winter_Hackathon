import { useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate, Outlet, useLocation } from 'react-router-dom';
import { GoogleOAuthProvider } from '@react-oauth/google';
import { useAuthStore } from './stores/authStore';
import { canAccessPath } from './lib/roles';
import api from './lib/api';
import AppLayout from './components/layout/AppLayout';
import Landing from './pages/Landing';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import Inventory from './pages/Inventory';
import InventoryNew from './pages/InventoryNew';
import Requests from './pages/Requests';
import RequestNew from './pages/RequestNew';
import Planner from './pages/Planner';
import Assignments from './pages/Assignments';
import Volunteer from './pages/Volunteer';
import Weather from './pages/Weather';
import Replanning from './pages/Replanning';
import Knowledge from './pages/Knowledge';
import Analytics from './pages/Analytics';
import Kits from './pages/Kits';
import Notifications from './pages/Notifications';
import Settings from './pages/Settings';

const GOOGLE_CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID || '';

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { isAuthenticated, accessToken, hasHydrated } = useAuthStore();

  if (!hasHydrated) {
    return (
      <div className="min-h-screen bg-navy flex items-center justify-center text-gray-400 text-sm">
        Loading…
      </div>
    );
  }

  if (!isAuthenticated || !accessToken) {
    return <Navigate to="/login" replace />;
  }
  return <>{children}</>;
}

function RoleRoute() {
  const location = useLocation();
  const role = useAuthStore((s) => s.user?.role);
  if (!canAccessPath(location.pathname, role)) {
    return <Navigate to="/dashboard" replace />;
  }
  return <Outlet />;
}

function UnauthorizedRedirect() {
  const logout = useAuthStore((s) => s.logout);
  useEffect(() => {
    api.setUnauthorizedHandler(() => {
      logout();
      if (window.location.pathname !== '/login') {
        window.location.replace('/login');
      }
    });
  }, [logout]);
  return null;
}

function AppRoutes() {
  return (
    <BrowserRouter>
      <UnauthorizedRedirect />
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route path="/login" element={<Login />} />
        <Route element={<ProtectedRoute><AppLayout /></ProtectedRoute>}>
          <Route element={<RoleRoute />}>
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/inventory" element={<Inventory />} />
            <Route path="/inventory/new" element={<InventoryNew />} />
            <Route path="/requests" element={<Requests />} />
            <Route path="/requests/new" element={<RequestNew />} />
            <Route path="/requests/:id" element={<Requests />} />
            <Route path="/planner" element={<Planner />} />
            <Route path="/planner/:id" element={<Planner />} />
            <Route path="/assignments" element={<Assignments />} />
            <Route path="/assignments/:id" element={<Assignments />} />
            <Route path="/volunteer" element={<Volunteer />} />
            <Route path="/weather" element={<Weather />} />
            <Route path="/replanning" element={<Replanning />} />
            <Route path="/knowledge" element={<Knowledge />} />
            <Route path="/kits" element={<Kits />} />
            <Route path="/analytics" element={<Analytics />} />
            <Route path="/notifications" element={<Notifications />} />
            <Route path="/settings" element={<Settings />} />
          </Route>
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

export default function App() {
  if (!GOOGLE_CLIENT_ID) {
    return <AppRoutes />;
  }
  return (
    <GoogleOAuthProvider clientId={GOOGLE_CLIENT_ID}>
      <AppRoutes />
    </GoogleOAuthProvider>
  );
}
