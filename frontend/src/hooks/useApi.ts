import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import api from '../lib/api';
import type { InventoryItem, ReliefRequest, AllocationPlan, Assignment, WeatherSnapshot, Notification, OverviewMetrics, ExtractionResult } from '../types';

// Inventory
export const useInventory = (orgId?: string) =>
  useQuery({ queryKey: ['inventory', orgId], queryFn: () => api.get<{ items: InventoryItem[]; count: number }>(`/inventory${orgId ? `?organisation_id=${orgId}` : ''}`) });

export const useInventorySummary = () =>
  useQuery({ queryKey: ['inventory-summary'], queryFn: () => api.get<any>('/inventory/summary') });

export const useCreateInventory = () => {
  const qc = useQueryClient();
  return useMutation({ mutationFn: (data: any) => api.post('/inventory', data), onSuccess: () => qc.invalidateQueries({ queryKey: ['inventory'] }) });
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
  return useMutation({ mutationFn: (id: string) => api.post(`/requests/${id}/confirm`), onSuccess: () => qc.invalidateQueries({ queryKey: ['requests'] }) });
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
  return useMutation({ mutationFn: (id: string) => api.post(`/allocations/${id}/approve`), onSuccess: () => { qc.invalidateQueries({ queryKey: ['allocations'] }); qc.invalidateQueries({ queryKey: ['assignments'] }); qc.invalidateQueries({ queryKey: ['inventory'] }); } });
};

export const useRejectAllocation = () => {
  const qc = useQueryClient();
  return useMutation({ mutationFn: (id: string) => api.post(`/allocations/${id}/reject`), onSuccess: () => qc.invalidateQueries({ queryKey: ['allocations'] }) });
};

export const useExplainAllocation = () =>
  useMutation({ mutationFn: (id: string) => api.post(`/allocations/${id}/explain`) });

// Assignments
export const useAssignments = (status?: string) =>
  useQuery({ queryKey: ['assignments', status], queryFn: () => api.get<{ items: Assignment[]; count: number }>(`/assignments${status ? `?status=${status}` : ''}`) });

export const useClaimAssignment = () => {
  const qc = useQueryClient();
  return useMutation({ mutationFn: (id: string) => api.post(`/assignments/${id}/claim`), onSuccess: () => qc.invalidateQueries({ queryKey: ['assignments'] }) });
};

export const usePickupAssignment = () => {
  const qc = useQueryClient();
  return useMutation({ mutationFn: (id: string) => api.post(`/assignments/${id}/pickup`), onSuccess: () => qc.invalidateQueries({ queryKey: ['assignments'] }) });
};

export const useDeliverAssignment = () => {
  const qc = useQueryClient();
  return useMutation({ mutationFn: (id: string) => api.post(`/assignments/${id}/deliver`), onSuccess: () => qc.invalidateQueries({ queryKey: ['assignments'] }) });
};

export const useConfirmDelivery = () => {
  const qc = useQueryClient();
  return useMutation({ mutationFn: (id: string) => api.post(`/assignments/${id}/confirm`), onSuccess: () => qc.invalidateQueries({ queryKey: ['assignments'] }) });
};

export const useCancelAssignment = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api.post(`/assignments/${id}/cancel`),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['assignments'] });
      qc.invalidateQueries({ queryKey: ['inventory'] });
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
    },
  });
};

// Weather
export const useWeather = (locationId: string) =>
  useQuery({ queryKey: ['weather', locationId], queryFn: () => api.get<WeatherSnapshot>(`/weather/${locationId}`), enabled: !!locationId });

export const useSimulateWeather = () =>
  useMutation({ mutationFn: (data: { location_id: string; scenario: string }) => api.post('/weather/simulate', data) });

// Replanning
export const useReplanning = () =>
  useQuery({ queryKey: ['replanning'], queryFn: () => api.get<{ items: any[]; count: number }>('/replanning') });

export const useGenerateReplanning = () => {
  const qc = useQueryClient();
  return useMutation({ mutationFn: () => api.post('/replanning/generate'), onSuccess: () => qc.invalidateQueries({ queryKey: ['replanning'] }) });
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
        message: string;
        index_chunks: number;
      }>('/knowledge/upload', form);
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ['knowledge-documents'] }),
  });
};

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
