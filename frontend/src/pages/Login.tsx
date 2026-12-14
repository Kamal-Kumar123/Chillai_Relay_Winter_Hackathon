import { useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { GoogleLogin, type CredentialResponse } from '@react-oauth/google';
import { Snowflake, User, Package, Truck, CheckCircle2 } from 'lucide-react';
import { useAuthStore } from '../stores/authStore';
import api from '../lib/api';

const ROLES = [
  { id: 'ngo', label: 'NGO Partner', icon: User, hint: 'Submit relief requests' },
  { id: 'collection_centre', label: 'Collection Centre', icon: Package, hint: 'Add donations / inventory' },
  { id: 'volunteer', label: 'Volunteer', icon: Truck, hint: 'Claim & deliver assignments' },
];

const GOOGLE_CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID as string | undefined;

export default function Login() {
  const navigate = useNavigate();
  const {
    login,
    setGoogleCredential,
    googleCredential,
    isAuthenticated,
    accessToken,
    hasHydrated,
  } = useAuthStore();

  const [googleProfileHint, setGoogleProfileHint] = useState('');
  const [selectedRole, setSelectedRole] = useState('ngo');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [btnReady, setBtnReady] = useState(false);
  const googleMounted = useRef(false);

  // Mount Google button once after paint — avoids StrictMode / GIS flicker
  useEffect(() => {
    const t = window.setTimeout(() => {
      if (!googleMounted.current) {
        googleMounted.current = true;
        setBtnReady(true);
      }
    }, 50);
    return () => window.clearTimeout(t);
  }, []);

  useEffect(() => {
    if (!hasHydrated) return;
    if (isAuthenticated && accessToken) {
      navigate('/dashboard', { replace: true });
    }
  }, [hasHydrated, isAuthenticated, accessToken, navigate]);

  const onGoogleSuccess = (response: CredentialResponse) => {
    if (!response.credential) {
      setError('Google did not return a credential.');
      return;
    }
    setError('');
    setGoogleCredential(response.credential);
    try {
      const payload = JSON.parse(atob(response.credential.split('.')[1]));
      setGoogleProfileHint(payload.email || payload.name || 'Google account verified');
    } catch {
      setGoogleProfileHint('Google account verified');
    }
  };

  const completeLogin = async () => {
    if (!googleCredential) {
      setError('Please sign in with Google first.');
      return;
    }
    setLoading(true);
    setError('');
    try {
      const result = await api.post<{
        user_id: string;
        role: string;
        organisation_id: string;
        display_name: string;
        email: string;
        picture?: string;
        access_token: string;
      }>('/auth/google', {
        credential: googleCredential,
        role: selectedRole,
      });

      if (!result.access_token) throw new Error('No access token returned');

      login(
        {
          user_id: result.user_id,
          role: result.role,
          organisation_id: result.organisation_id,
          display_name: result.display_name,
          email: result.email,
          picture: result.picture,
        },
        result.access_token,
      );
      navigate('/dashboard', { replace: true });
    } catch (e: any) {
      setError(e?.message || 'Google login failed. Is the backend running with the same Client ID?');
    } finally {
      setLoading(false);
    }
  };

  if (!hasHydrated) {
    return (
      <div className="min-h-screen bg-navy flex items-center justify-center text-gray-400 text-sm">
        Loading…
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-navy flex items-center justify-center p-6">
      <div className="max-w-lg w-full">
        <div className="text-center mb-8">
          <Snowflake className="w-12 h-12 text-glacier mx-auto mb-4" />
          <h1 className="text-2xl font-bold text-glacier">Chillai Relay</h1>
          <p className="text-gray-400 mt-2">Sign in with Google to continue</p>
        </div>

        <div className="card space-y-5">
          {!GOOGLE_CLIENT_ID ? (
            <div className="text-sm text-amber-300 bg-amber-500/10 border border-amber-500/30 rounded-lg p-3">
              Set <code className="text-glacier">VITE_GOOGLE_CLIENT_ID</code> and restart frontend.
            </div>
          ) : (
            <div className="flex flex-col items-center gap-3 min-h-[44px]">
              {btnReady && !googleCredential && (
                <div className="google-btn-stable">
                  <GoogleLogin
                    onSuccess={onGoogleSuccess}
                    onError={() => setError('Google sign-in was cancelled or failed.')}
                    theme="filled_black"
                    shape="rectangular"
                    text="signin_with"
                    size="large"
                    width="320"
                    useOneTap={false}
                    auto_select={false}
                    cancel_on_tap_outside
                  />
                </div>
              )}
              {googleCredential && (
                <p className="text-xs text-teal flex items-center gap-1">
                  <CheckCircle2 className="w-3.5 h-3.5" />
                  {googleProfileHint}
                </p>
              )}
            </div>
          )}

          <div className={googleCredential ? 'opacity-100' : 'opacity-40 pointer-events-none'}>
            <p className="text-sm text-gray-400 mb-2">Then choose your workspace role</p>
            <p className="text-xs text-gray-500 mb-3">
              Coordinator access is not self-serve — request it later from Settings (existing coordinator must approve).
              Bootstrap coordinators are assigned automatically on sign-in.
            </p>
            <div className="space-y-2">
              {ROLES.map((role) => (
                <button
                  key={role.id}
                  type="button"
                  onClick={() => setSelectedRole(role.id)}
                  className={`w-full card hover:border-glacier/50 transition-all flex items-center gap-4 text-left ${
                    selectedRole === role.id ? 'border-glacier/60 bg-glacier/5' : ''
                  }`}
                >
                  <div className="p-2 rounded-lg bg-navy">
                    <role.icon className="w-5 h-5 text-glacier" />
                  </div>
                  <div>
                    <p className="font-medium text-gray-200">{role.label}</p>
                    <p className="text-xs text-gray-500">{role.hint}</p>
                  </div>
                </button>
              ))}
            </div>
          </div>

          <button
            className="btn-primary w-full"
            disabled={!googleCredential || loading || !GOOGLE_CLIENT_ID}
            onClick={completeLogin}
          >
            {loading ? 'Signing in…' : 'Continue to Dashboard'}
          </button>

          {error && <p className="text-sm text-red-400 text-center">{error}</p>}
        </div>
      </div>
    </div>
  );
}
