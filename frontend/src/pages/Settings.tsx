import { useEffect, useMemo, useState } from 'react';
import { Settings as SettingsIcon, Server, Brain, Shield, Pencil, CheckCircle2, MapPin } from 'lucide-react';
import {
  useHealth,
  useMe,
  useCoordinatorRequests,
  useRequestCoordinator,
  useApproveCoordinator,
  useRejectCoordinator,
  useUpdateProfile,
  useOrganisations,
  useSetCentreHub,
} from '../hooks/useApi';
import { useAuthStore } from '../stores/authStore';

const SEEDED_HUB_IDS = new Set([
  'org-centre-srinagar',
  'org-centre-sonamarg',
  'org-centre-anantnag',
  'org-centre-baramulla',
  'org-centre-1',
]);

export default function Settings() {
  const { user, login, accessToken } = useAuthStore();
  const { data: health } = useHealth();
  const { data: me } = useMe();
  const isCoordinator = user?.role === 'coordinator';
  const isCentre = user?.role === 'collection_centre';
  const { data: requests, isLoading: loadingRequests } = useCoordinatorRequests(isCoordinator);
  const { data: orgsData } = useOrganisations();
  const requestMutation = useRequestCoordinator();
  const approveMutation = useApproveCoordinator();
  const rejectMutation = useRejectCoordinator();
  const profileMutation = useUpdateProfile();
  const hubMutation = useSetCentreHub();
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [displayName, setDisplayName] = useState(user?.display_name || '');
  const [editingProfile, setEditingProfile] = useState(false);
  const [profileSaved, setProfileSaved] = useState(false);
  const [profileError, setProfileError] = useState('');
  const [hubId, setHubId] = useState('');
  const [editingLocation, setEditingLocation] = useState(false);
  const [hubSaved, setHubSaved] = useState(false);
  const [hubError, setHubError] = useState('');
  const [savedHubId, setSavedHubId] = useState('');

  useEffect(() => {
    setDisplayName(me?.display_name || user?.display_name || '');
  }, [me?.display_name, user?.display_name]);

  const hubs = useMemo(
    () =>
      (orgsData?.items || []).filter((o: any) => {
        if (!SEEDED_HUB_IDS.has(o.organisation_id)) return false;
        if (o.type !== 'collection_centre') return false;
        if (!o.location_name) return false;
        const lat = Number(o.latitude);
        const lng = Number(o.longitude);
        return Number.isFinite(lat) && Number.isFinite(lng) && !(lat === 0 && lng === 0);
      }),
    [orgsData],
  );

  const myOrg = useMemo(() => {
    const id = me?.organisation_id || user?.organisation_id;
    return (orgsData?.items || []).find((o: any) => o.organisation_id === id);
  }, [orgsData, me?.organisation_id, user?.organisation_id]);

  // Sync from org when not editing (same idea as display name)
  useEffect(() => {
    if (editingLocation) return;
    const linked = (myOrg as any)?.hub_organisation_id;
    let next = '';
    if (linked && SEEDED_HUB_IDS.has(linked)) {
      next = linked;
    } else {
      const byLocation = hubs.find(
        (h: any) => h.location_name && h.location_name === (myOrg as any)?.location_name,
      );
      if (byLocation) next = byLocation.organisation_id;
      else if (!(myOrg as any)?.location_name && hubs.length) next = hubs[0].organisation_id;
    }
    if (next) {
      setHubId(next);
      setSavedHubId(next);
    }
  }, [myOrg, hubs, editingLocation]);

  const selectedHub = hubs.find((h: any) => h.organisation_id === (savedHubId || hubId));
  const hasSavedLocation = Boolean((myOrg as any)?.location_name);
  const requestStatus = me?.coordinator_request_status || 'none';

  const handleSaveHub = async () => {
    setHubError('');
    setHubSaved(false);
    if (!hubId) {
      setHubError('Pick a location first.');
      return;
    }
    try {
      const res = await hubMutation.mutateAsync({ hub_organisation_id: hubId });
      if (res.access_token) {
        login(
          {
            user_id: res.user_id,
            role: res.role,
            organisation_id: res.organisation_id,
            display_name: res.display_name,
            email: res.email,
          },
          res.access_token,
        );
      } else if (accessToken && user) {
        login({ ...user, organisation_id: res.organisation_id, display_name: res.display_name }, accessToken);
      }
      setSavedHubId(hubId);
      setEditingLocation(false);
      setHubSaved(true);
      window.setTimeout(() => setHubSaved(false), 4000);
    } catch (e: any) {
      setHubError(e?.message || 'Could not set location.');
    }
  };

  const handleCancelLocationEdit = () => {
    setHubId(savedHubId || hubId);
    setEditingLocation(false);
    setHubError('');
  };

  const handleSaveProfile = async () => {
    setProfileError('');
    setProfileSaved(false);
    try {
      const res = await profileMutation.mutateAsync({ display_name: displayName.trim() });
      if (accessToken && user) {
        login(
          {
            ...user,
            display_name: res.display_name,
          },
          accessToken,
        );
      }
      setDisplayName(res.display_name);
      setEditingProfile(false);
      setProfileSaved(true);
      window.setTimeout(() => setProfileSaved(false), 4000);
    } catch (e: any) {
      setProfileError(e?.message || 'Could not update profile.');
    }
  };

  const handleCancelEdit = () => {
    setDisplayName(me?.display_name || user?.display_name || '');
    setEditingProfile(false);
    setProfileError('');
  };

  const handleRequest = async () => {
    setMessage('');
    setError('');
    try {
      const res = (await requestMutation.mutateAsync()) as { message?: string };
      setMessage(res?.message || 'Request sent.');
    } catch (e: any) {
      setError(e?.message || 'Could not send request.');
    }
  };

  const handleApprove = async (userId: string) => {
    setMessage('');
    setError('');
    try {
      const res = (await approveMutation.mutateAsync(userId)) as { message?: string };
      setMessage(res?.message || 'Approved.');
    } catch (e: any) {
      setError(e?.message || 'Approve failed.');
    }
  };

  const handleReject = async (userId: string) => {
    setMessage('');
    setError('');
    try {
      const res = (await rejectMutation.mutateAsync(userId)) as { message?: string };
      setMessage(res?.message || 'Rejected.');
    } catch (e: any) {
      setError(e?.message || 'Reject failed.');
    }
  };

  const llmProvider = health?.llm_provider || 'unknown';
  const futureNote =
    llmProvider === 'groq'
      ? 'Amazon Bedrock kept as future/AWS-hackathon provider (set LLM_PROVIDER=bedrock when quota allows).'
      : llmProvider === 'bedrock'
        ? 'Running on Amazon Bedrock.'
        : 'Cloud providers: Groq (current demo) or Amazon Bedrock (future).';

  return (
    <div className="space-y-6 max-w-2xl mx-auto">
      <h1 className="text-2xl font-bold">Settings</h1>

      <div className="card">
        <h3 className="font-semibold mb-3 flex items-center gap-2">
          <SettingsIcon className="w-4 h-4 text-glacier" /> Profile
        </h3>
        <div className="space-y-3 text-sm">
          <p>
            <span className="text-gray-400">User ID:</span> {user?.user_id}
          </p>
          <p>
            <span className="text-gray-400">Role:</span>{' '}
            <span className="capitalize">{user?.role?.replace('_', ' ')}</span>
          </p>
          <p>
            <span className="text-gray-400">Organisation:</span>{' '}
            {me?.organisation_id || user?.organisation_id}
          </p>
          <p>
            <span className="text-gray-400">Email:</span> {user?.email}
          </p>
          {isCentre && (
            <p>
              <span className="text-gray-400">Location:</span>{' '}
              <span className="text-white">
                {(myOrg as any)?.location_name || 'Not set — choose a hub below'}
              </span>
            </p>
          )}

          <div className="pt-1">
            <p className="text-xs text-gray-400 mb-1">Display name</p>
            {!editingProfile ? (
              <div className="flex items-center gap-3 flex-wrap">
                <p className="text-white font-medium">{displayName || '—'}</p>
                <button
                  type="button"
                  className="btn-secondary text-xs inline-flex items-center gap-1"
                  onClick={() => {
                    setProfileSaved(false);
                    setProfileError('');
                    setEditingProfile(true);
                  }}
                >
                  <Pencil className="w-3 h-3" />
                  Edit
                </button>
              </div>
            ) : (
              <div className="space-y-2">
                <input
                  className="input-field text-sm"
                  value={displayName}
                  onChange={(e) => setDisplayName(e.target.value)}
                  spellCheck={false}
                  autoFocus
                />
                <div className="flex gap-2 flex-wrap">
                  <button
                    type="button"
                    className="btn-primary text-sm"
                    onClick={handleSaveProfile}
                    disabled={profileMutation.isPending || !displayName.trim()}
                  >
                    {profileMutation.isPending ? 'Saving…' : 'Save profile'}
                  </button>
                  <button
                    type="button"
                    className="btn-secondary text-sm"
                    onClick={handleCancelEdit}
                    disabled={profileMutation.isPending}
                  >
                    Cancel
                  </button>
                </div>
              </div>
            )}
          </div>

          {profileSaved && (
            <div className="flex items-center gap-2 text-sm text-teal bg-teal/10 border border-teal/30 rounded-lg px-3 py-2">
              <CheckCircle2 className="w-4 h-4 shrink-0" />
              Saved successfully
            </div>
          )}
          {profileError && <p className="text-sm text-critical">{profileError}</p>}
        </div>
      </div>

      {isCentre && (
        <div className="card">
          <h3 className="font-semibold mb-3 flex items-center gap-2">
            <MapPin className="w-4 h-4 text-glacier" /> Collection centre location
          </h3>
          <p className="text-sm text-gray-400 mb-3">
            Choose which Kashmir hub you operate. This sets your map pin and donation location.
          </p>
          <div className="space-y-3">
            {hubs.length === 0 ? (
              <p className="text-sm text-gray-500">No hubs loaded — hard refresh, or restart backend seed.</p>
            ) : !editingLocation && hasSavedLocation ? (
              <div className="flex items-center gap-3 flex-wrap">
                <div>
                  <p className="text-white font-medium text-sm">
                    {(myOrg as any)?.location_name || selectedHub?.location_name || '—'}
                  </p>
                  <p className="text-xs text-gray-500 mt-0.5">
                    {(myOrg as any)?.name || selectedHub?.name || ''}
                  </p>
                </div>
                <button
                  type="button"
                  className="btn-secondary text-xs inline-flex items-center gap-1"
                  onClick={() => {
                    setHubSaved(false);
                    setHubError('');
                    setHubId(savedHubId || hubId);
                    setEditingLocation(true);
                  }}
                >
                  <Pencil className="w-3 h-3" />
                  Edit
                </button>
              </div>
            ) : (
              <div className="space-y-2">
                <select
                  className="input-field text-sm"
                  value={hubId}
                  onChange={(e) => setHubId(e.target.value)}
                  autoFocus={editingLocation}
                >
                  {hubs.map((h: any) => (
                    <option key={h.organisation_id} value={h.organisation_id} className="bg-navy text-gray-100">
                      {h.location_name} — {h.name}
                    </option>
                  ))}
                </select>
                <div className="flex gap-2 flex-wrap">
                  <button
                    type="button"
                    className="btn-primary text-sm"
                    onClick={handleSaveHub}
                    disabled={hubMutation.isPending || !hubId}
                  >
                    {hubMutation.isPending ? 'Saving…' : 'Save location'}
                  </button>
                  {hasSavedLocation && (
                    <button
                      type="button"
                      className="btn-secondary text-sm"
                      onClick={handleCancelLocationEdit}
                      disabled={hubMutation.isPending}
                    >
                      Cancel
                    </button>
                  )}
                </div>
              </div>
            )}
            {hubSaved && (
              <div className="flex items-center gap-2 text-sm text-teal bg-teal/10 border border-teal/30 rounded-lg px-3 py-2">
                <CheckCircle2 className="w-4 h-4 shrink-0" />
                Saved successfully
              </div>
            )}
            {hubError && <p className="text-sm text-critical">{hubError}</p>}
          </div>
        </div>
      )}

      <div className="card">
        <h3 className="font-semibold mb-3 flex items-center gap-2">
          <Shield className="w-4 h-4 text-glacier" /> Coordinator Access
        </h3>
        {isCoordinator ? (
          <div className="space-y-4">
            <p className="text-sm text-gray-400">Pending requests to become coordinator</p>
            {loadingRequests ? (
              <p className="text-sm text-gray-500">Loading…</p>
            ) : (requests?.items?.length ?? 0) === 0 ? (
              <p className="text-sm text-gray-500">No pending requests.</p>
            ) : (
              <div className="space-y-3">
                {requests!.items.map((req) => (
                  <div
                    key={req.user_id}
                    className="flex items-center justify-between gap-3 border border-gray-700 rounded-lg p-3"
                  >
                    <div className="text-sm min-w-0">
                      <p className="font-medium text-gray-200 truncate">{req.display_name}</p>
                      <p className="text-xs text-gray-500 truncate">{req.email}</p>
                      <p className="text-xs text-gray-500 capitalize">
                        Current role: {req.role.replace('_', ' ')}
                      </p>
                    </div>
                    <div className="flex gap-2 shrink-0">
                      <button
                        className="btn-success text-xs"
                        disabled={approveMutation.isPending}
                        onClick={() => handleApprove(req.user_id)}
                      >
                        Approve
                      </button>
                      <button
                        className="btn-secondary text-xs"
                        disabled={rejectMutation.isPending}
                        onClick={() => handleReject(req.user_id)}
                      >
                        Reject
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        ) : (
          <div className="space-y-3 text-sm">
            <p className="text-gray-400">
              Coordinator cannot be self-assigned. Request access; an existing coordinator must approve.
            </p>
            {requestStatus === 'pending' && (
              <p className="text-warning">Your request is pending approval.</p>
            )}
            {requestStatus === 'approved' && (
              <p className="text-success">Approved — sign out and sign in again to use coordinator.</p>
            )}
            {requestStatus === 'rejected' && (
              <p className="text-critical">Previous request was rejected. You can request again.</p>
            )}
            <button
              className="btn-primary"
              disabled={
                requestMutation.isPending ||
                requestStatus === 'pending' ||
                requestStatus === 'approved'
              }
              onClick={handleRequest}
            >
              {requestMutation.isPending ? 'Sending…' : 'Request coordinator access'}
            </button>
          </div>
        )}
        {message && <p className="text-sm text-teal mt-3">{message}</p>}
        {error && <p className="text-sm text-critical mt-3">{error}</p>}
      </div>

      <div className="card">
        <h3 className="font-semibold mb-3 flex items-center gap-2">
          <Server className="w-4 h-4 text-teal" /> System Status
        </h3>
        <div className="space-y-2 text-sm">
          <div className="flex items-center gap-2">
            <div
              className={`w-2 h-2 rounded-full ${health?.status === 'healthy' ? 'bg-success' : 'bg-critical'}`}
            />
            <span>API: {health?.status || 'unknown'}</span>
          </div>
          <p>
            <span className="text-gray-400">Environment:</span> {health?.environment || 'N/A'}
          </p>
          <p>
            <span className="text-gray-400">Auth:</span> {health?.auth_provider || 'google'} + JWT
          </p>
          <p>
            <span className="text-gray-400">Weather:</span> {health?.weather_provider || 'N/A'}
          </p>
          <p>
            <span className="text-gray-400">Version:</span> {health?.version || '0.1.0'}
          </p>
        </div>
      </div>

      <div className="card">
        <h3 className="font-semibold mb-3 flex items-center gap-2">
          <Brain className="w-4 h-4 text-glacier" /> AI Configuration
        </h3>
        <div className="space-y-2 text-sm text-gray-400">
          <p>
            Provider: <span className="text-gray-200 uppercase">{llmProvider}</span>
          </p>
          <p>
            Model: <span className="text-gray-200">{health?.llm_model || 'N/A'}</span>
          </p>
          <p>
            Cloud LLM:{' '}
            <span className="text-gray-200">
              {health?.allow_cloud_llm ? 'Allowed' : 'Blocked (local/dev gate)'}
            </span>
          </p>
          <p className="text-xs text-gray-500 pt-1">{futureNote}</p>
          <p className="text-xs text-gray-500">
            AI: needs extraction · allocation explain · knowledge RAG
          </p>
        </div>
      </div>
    </div>
  );
}
