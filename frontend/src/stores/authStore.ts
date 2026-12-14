import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { User } from '../types';
import api from '../lib/api';

interface AuthState {
  user: User | null;
  accessToken: string | null;
  googleCredential: string | null;
  isAuthenticated: boolean;
  hasHydrated: boolean;
  login: (user: User, accessToken: string) => void;
  setGoogleCredential: (credential: string | null) => void;
  logout: () => void;
  hydrateApi: () => void;
  setHasHydrated: (v: boolean) => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      user: null,
      accessToken: null,
      googleCredential: null,
      isAuthenticated: false,
      hasHydrated: false,
      login: (user, accessToken) => {
        api.setAuth(accessToken, user.user_id);
        set({
          user,
          accessToken,
          isAuthenticated: true,
          googleCredential: null,
        });
      },
      setGoogleCredential: (credential) => set({ googleCredential: credential }),
      logout: () => {
        api.clearAuth();
        set({
          user: null,
          accessToken: null,
          googleCredential: null,
          isAuthenticated: false,
        });
      },
      hydrateApi: () => {
        const { accessToken, user } = get();
        if (accessToken && user) {
          api.setAuth(accessToken, user.user_id);
        }
      },
      setHasHydrated: (v) => set({ hasHydrated: v }),
    }),
    {
      name: 'chillai-auth',
      // Do not persist googleCredential — causes remount / flicker
      partialize: (state) => ({
        user: state.user,
        accessToken: state.accessToken,
        isAuthenticated: state.isAuthenticated,
      }),
      onRehydrateStorage: () => (state) => {
        state?.hydrateApi();
        useAuthStore.getState().setHasHydrated(true);
      },
    }
  )
);

// If nothing was in storage, still mark hydrated shortly after boot
if (typeof window !== 'undefined') {
  setTimeout(() => {
    if (!useAuthStore.getState().hasHydrated) {
      useAuthStore.getState().setHasHydrated(true);
    }
  }, 100);
}
