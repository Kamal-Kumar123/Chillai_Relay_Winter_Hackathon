import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import api from '../lib/api';
import type { InventoryItem, ReliefRequest, AllocationPlan, Assignment, WeatherSnapshot, Notification, OverviewMetrics, ExtractionResult } from '../types';

// Inventory
export const useInventory = (filters?: { orgId?: string; location?: string }) =>
  useQuery({
    queryKey: ['inventory', filters?.orgId, filters?.location],
    queryFn: () => {
      const params = new URLSearchParams();
      if (filters?.orgId) params.set('organisation_id', filters.orgId);
      if (filters?.location) params.set('location_name', filters.location);
      const q = params.toString();
      return api.get<{ items: InventoryItem[]; count: number }>(`/inventory${q ? `?${q}` : ''}`);
    },
  });

export const useInventorySummary = () =>
  useQuery({ queryKey: ['inventory-summary'], queryFn: () => api.get<any>('/inventory/summary') });

const invalidateInventory = (qc: ReturnType<typeof useQueryClient>) => {
  qc.invalidateQueries({ queryKey: ['inventory'] });
  qc.invalidateQueries({ queryKey: ['inventory-summary'] });
  qc.invalidateQueries({ queryKey: ['analytics-overview'] });
};

export const useCreateInventory = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: any) => api.post<InventoryItem>('/inventory', data),
    onSuccess: () => invalidateInventory(qc),
  });
};

export const useUpdateInventory = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: Record<string, unknown> }) =>
      api.patch<InventoryItem>(`/inventory/${id}`, data),
    onSuccess: () => invalidateInventory(qc),
  });
};

export const useWithdrawInventory = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, quantity, reason }: { id: string; quantity: number; reason: string }) =>
      api.post<InventoryItem>(`/inventory/${id}/withdraw`, { quantity, reason }),
    onSuccess: () => invalidateInventory(qc),
  });
};

// Requests
export const useRequests = (status?: string) =>
  useQuery({ queryKey: ['requests', status], queryFn: () => api.get<{ items: ReliefRequest[]; count: number }>(`/requests${status ? `?status=${status}` : ''}`) });

export const useExtractNeeds = () =>
  useMutation({ mutationFn: (data: { text: string }) => api.post<ExtractionResult>('/requests/extract', data) });

export const useCreateRequest = () => {
  const qc = useQueryClient();
  return useMutation({ mutationFn: (data: any) => api.post('/requests', data), onSuccess: () => qc.invalidateQueries({ queryKey: ['requests'] }) });
};

export const useConfirmRequest = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api.post(`/requests/${id}/confirm`),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['requests'] });
      qc.invalidateQueries({ queryKey: ['notifications'] });
    },
  });
};

export const useCancelRequest = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api.post(`/requests/${id}/cancel`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['requests'] }),
  });
};

// Allocations
export const useAllocations = () =>
  useQuery({ queryKey: ['allocations'], queryFn: () => api.get<{ items: AllocationPlan[]; count: number }>('/allocations') });

export const useGenerateAllocation = () => {
  const qc = useQueryClient();
  return useMutation({ mutationFn: (data: any) => api.post('/allocations/generate', data), onSuccess: () => qc.invalidateQueries({ queryKey: ['allocations'] }) });
};

export const useApproveAllocation = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api.post(`/allocations/${id}/approve`),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['allocations'] });
      qc.invalidateQueries({ queryKey: ['assignments'] });
      qc.invalidateQueries({ queryKey: ['inventory'] });
      qc.invalidateQueries({ queryKey: ['notifications'] });
    },
  });
};

export const useRejectAllocation = () => {
  const qc = useQueryClient();
  return useMutation({ mutationFn: (id: string) => api.post(`/allocations/${id}/reject`), onSuccess: () => qc.invalidateQueries({ queryKey: ['allocations'] }) });
};

export const useExplainAllocation = () =>
  useMutation({
    mutationFn: (id: string) =>
      api.post<{
        summary?: string;
        priority_reasoning?: string;
        shortage_explanation?: string;
        weather_impact?: string;
        recommendations?: string[];
      }>(`/allocations/${id}/explain`),
  });

// Assignments
export const useAssignments = (status?: string) =>
  useQuery({ queryKey: ['assignments', status], queryFn: () => api.get<{ items: Assignment[]; count: number }>(`/assignments${status ? `?status=${status}` : ''}`) });

export const useAvailableVolunteers = (enabled = true) =>
  useQuery({
    queryKey: ['available-volunteers'],
    queryFn: () =>
      api.get<{ items: { user_id: string; display_name: string; email?: string }[]; count: number }>(
        '/assignments/available-volunteers',
      ),
    enabled,
  });

export const useAssignVolunteer = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ assignmentId, volunteerId }: { assignmentId: string; volunteerId: string }) =>
      api.post(`/assignments/${assignmentId}/assign`, { volunteer_id: volunteerId }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['assignments'] });
      qc.invalidateQueries({ queryKey: ['notifications'] });
    },
  });
};

export const useClaimAssignment = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api.post(`/assignments/${id}/claim`),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['assignments'] });
      qc.invalidateQueries({ queryKey: ['notifications'] });
    },
  });
};

export const usePickupAssignment = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api.post(`/assignments/${id}/pickup`),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['assignments'] });
      qc.invalidateQueries({ queryKey: ['inventory'] });
    },
  });
};

export const useDeliverAssignment = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api.post(`/assignments/${id}/deliver`),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['assignments'] });
      qc.invalidateQueries({ queryKey: ['notifications'] });
    },
  });
};

export const useConfirmDelivery = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api.post(`/assignments/${id}/confirm`),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['assignments'] });
      qc.invalidateQueries({ queryKey: ['inventory'] });
      qc.invalidateQueries({ queryKey: ['notifications'] });
      qc.invalidateQueries({ queryKey: ['analytics-overview'] });
      qc.invalidateQueries({ queryKey: ['requests'] });
    },
  });
};

export const useCancelAssignment = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api.post(`/assignments/${id}/cancel`),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['assignments'] });
      qc.invalidateQueries({ queryKey: ['inventory'] });
      qc.invalidateQueries({ queryKey: ['notifications'] });
    },
  });
};

export const useReportDisruption = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, reason }: { id: string; reason: string }) =>
      api.post(`/assignments/${id}/report-disruption`, { reason }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['assignments'] });
      qc.invalidateQueries({ queryKey: ['inventory'] });
      qc.invalidateQueries({ queryKey: ['notifications'] });
    },
  });
};

// Weather
export const useWeather = (locationId: string) =>
  useQuery({ queryKey: ['weather', locationId], queryFn: () => api.get<WeatherSnapshot>(`/weather/${locationId}`), enabled: !!locationId });

export const useRefreshWeather = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: () => api.post('/weather/refresh'),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['weather'] }),
  });
};

export const useSimulateWeather = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: { location_id: string; scenario: string }) => api.post('/weather/simulate', data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['weather'] }),
  });
};

// Replanning
export const useReplanning = () =>
  useQuery({ queryKey: ['replanning'], queryFn: () => api.get<{ items: any[]; count: number }>('/replanning') });

export const useGenerateReplanning = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: () => api.post('/replanning/generate'),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['replanning'] });
      qc.invalidateQueries({ queryKey: ['notifications'] });
    },
  });
};

export const useApproveReplanning = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api.post(`/replanning/${id}/approve`),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['replanning'] });
      qc.invalidateQueries({ queryKey: ['assignments'] });
      qc.invalidateQueries({ queryKey: ['inventory'] });
      qc.invalidateQueries({ queryKey: ['notifications'] });
      qc.invalidateQueries({ queryKey: ['analytics-overview'] });
    },
  });
};

export const useRejectReplanning = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api.post(`/replanning/${id}/reject`),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['replanning'] });
      qc.invalidateQueries({ queryKey: ['notifications'] });
    },
  });
};

// Kits
export const useKitTemplates = () =>
  useQuery({ queryKey: ['kits'], queryFn: () => api.get<any[]>('/kits/templates') });

export const useCalculateKits = () =>
  useMutation({ mutationFn: (data: any) => api.post('/kits/calculate', data) });

// Notifications
export const useNotifications = () =>
  useQuery({ queryKey: ['notifications'], queryFn: () => api.get<{ items: Notification[]; count: number }>('/notifications'), refetchInterval: 30000 });

// Analytics
export const useAnalyticsOverview = () =>
  useQuery({ queryKey: ['analytics-overview'], queryFn: () => api.get<OverviewMetrics>('/analytics/overview') });

export const useAnalyticsFulfilment = () =>
  useQuery({ queryKey: ['analytics-fulfilment'], queryFn: () => api.get<any>('/analytics/fulfilment') });

export const useBenchmark = () =>
  useMutation({ mutationFn: () => api.post('/analytics/benchmark') });

// Knowledge
export const useKnowledgeSearch = () =>
  useMutation({ mutationFn: (data: { query: string; top_k?: number }) => api.post('/knowledge/search', data) });

export const useKnowledgeStatus = () =>
  useQuery({
    queryKey: ['knowledge-status'],
    queryFn: () =>
      api.get<{
        provider: string;
        model: string;
        llm_ok: boolean;
        detail: string;
        extractive_fallback: boolean;
        index_chunks: number;
      }>('/knowledge/status'),
    refetchInterval: 60_000,
  });

export const useKnowledgeDocuments = () =>
  useQuery({
    queryKey: ['knowledge-documents'],
    queryFn: () =>
      api.get<{ documents: Array<{ filename: string; chunks: number; words: number }>; count: number }>(
        '/knowledge/documents',
      ),
  });

export const useKnowledgeUpload = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (file: File) => {
      const form = new FormData();
      form.append('file', file);
      return api.upload<{
        ok: boolean;
        filename: string;
        chunks_created: number;
        replaced?: boolean;
        message: string;
        index_chunks: number;
      }>('/knowledge/upload', form);
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ['knowledge-documents'] }),
  });
};

export const useKnowledgeDeleteDocument = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (filename: string) =>
      api.delete<{ ok: boolean; filename: string; message: string }>(
        `/knowledge/documents/${encodeURIComponent(filename)}`,
      ),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['knowledge-documents'] }),
  });
};

export const useKnowledgeSessions = () =>
  useQuery({
    queryKey: ['knowledge-sessions'],
    queryFn: () =>
      api.get<{
        sessions: Array<{ id: string; title: string; created_at: string; updated_at: string }>;
        count: number;
      }>('/knowledge/sessions'),
  });

export const useKnowledgeCreateSession = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (title?: string) =>
      api.post<{ id: string; title: string }>('/knowledge/sessions', { title: title || 'New chat' }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['knowledge-sessions'] }),
  });
};

export const useKnowledgeDeleteSession = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (sessionId: string) => api.delete<{ ok: boolean }>(`/knowledge/sessions/${sessionId}`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['knowledge-sessions'] }),
  });
};

export const useKnowledgeMessages = (sessionId: string | null) =>
  useQuery({
    queryKey: ['knowledge-messages', sessionId],
    enabled: !!sessionId,
    queryFn: () =>
      api.get<{
        session: { id: string; title: string };
        messages: Array<{
          id: string;
          role: string;
          content: string;
          citations?: Array<{ source: string; page: number | string; excerpt?: string }>;
          mode?: string;
          created_at: string;
        }>;
      }>(`/knowledge/sessions/${sessionId}/messages`),
  });

// AI
export const useOrchestrate = () =>
  useMutation({ mutationFn: (data: { query: string }) => api.post('/ai/orchestrate', data) });

// Auth
export const useDevLogin = () =>
  useMutation({ mutationFn: (data: { user_id: string }) => api.post('/auth/dev-login', data) });

export const useOrganisations = () =>
  useQuery({ queryKey: ['organisations'], queryFn: () => api.get<{ items: any[]; count: number }>('/auth/organisations') });

export const useMe = () =>
  useQuery({
    queryKey: ['auth-me'],
    queryFn: () =>
      api.get<{
        user_id: string;
        role: string;
        organisation_id: string;
        display_name: string;
        email: string;
        coordinator_request_status?: string;
      }>('/auth/me'),
  });

export const useUpdateProfile = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: { display_name: string }) =>
      api.patch<{
        user_id: string;
        role: string;
        organisation_id: string;
        display_name: string;
        email: string;
        coordinator_request_status?: string;
      }>('/auth/me', data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['auth-me'] }),
  });
};

export const useSetCentreHub = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: { hub_organisation_id: string }) =>
      api.patch<{
        user_id: string;
        role: string;
        organisation_id: string;
        display_name: string;
        email: string;
        access_token?: string;
        coordinator_request_status?: string;
      }>('/auth/me/centre-hub', data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['auth-me'] });
      qc.invalidateQueries({ queryKey: ['organisations'] });
      qc.invalidateQueries({ queryKey: ['inventory'] });
    },
  });
};

export const useCoordinatorRequests = (enabled = true) =>
  useQuery({
    queryKey: ['coordinator-requests'],
    queryFn: () =>
      api.get<{
        items: Array<{
          user_id: string;
          email: string;
          display_name: string;
          role: string;
          coordinator_request_status: string;
          coordinator_request_at?: string;
        }>;
        count: number;
      }>('/auth/coordinator-requests'),
    enabled,
  });

export const useRequestCoordinator = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: () => api.post('/auth/coordinator-request'),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['auth-me'] }),
  });
};

export const useApproveCoordinator = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (userId: string) =>
      api.post(`/auth/coordinator-requests/${encodeURIComponent(userId)}/approve`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['coordinator-requests'] }),
  });
};

export const useRejectCoordinator = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (userId: string) =>
      api.post(`/auth/coordinator-requests/${encodeURIComponent(userId)}/reject`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['coordinator-requests'] }),
  });
};

// Health
export const useHealth = () =>
  useQuery({ queryKey: ['health'], queryFn: () => api.get<any>('/health') });
