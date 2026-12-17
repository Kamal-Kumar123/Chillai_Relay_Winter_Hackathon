const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api/v1';

interface ApiOptions extends RequestInit {
  userId?: string;
}

class ApiClient {
  private baseUrl: string;
  private currentUserId: string = '';
  private accessToken: string | null = null;
  private onUnauthorized: (() => void) | null = null;
  private handlingUnauthorized = false;

  constructor(baseUrl: string) {
    this.baseUrl = baseUrl;
  }

  setAuth(token: string, userId: string) {
    this.accessToken = token;
    this.currentUserId = userId;
  }

  clearAuth() {
    this.accessToken = null;
    this.currentUserId = '';
  }

  /** Called once on 401 — clear session + redirect to login (no error UI). */
  setUnauthorizedHandler(handler: () => void) {
    this.onUnauthorized = handler;
  }

  private handleUnauthorized(): never {
    if (!this.handlingUnauthorized) {
      this.handlingUnauthorized = true;
      this.clearAuth();
      this.onUnauthorized?.();
    }
    throw new ApiError('UNAUTHORIZED', 'Redirecting to login…', 401);
  }

  setUser(userId: string) {
    this.currentUserId = userId;
  }

  getUser() {
    return this.currentUserId;
  }

  private authHeaders(userId?: string, json = true): Record<string, string> {
    const headers: Record<string, string> = {};
    if (json) headers['Content-Type'] = 'application/json';
    if (this.accessToken) headers['Authorization'] = `Bearer ${this.accessToken}`;
    const uid = userId || this.currentUserId;
    if (uid) headers['X-User-Id'] = uid;
    return headers;
  }

  private async request<T>(path: string, options: ApiOptions = {}): Promise<T> {
    const { userId, ...fetchOptions } = options;
    const headers: Record<string, string> = {
      ...this.authHeaders(userId, true),
      ...(fetchOptions.headers as Record<string, string> || {}),
    };

    const response = await fetch(`${this.baseUrl}${path}`, {
      ...fetchOptions,
      headers,
    });

    if (response.status === 401) {
      this.handleUnauthorized();
    }

    if (!response.ok) {
      const error = await response.json().catch(() => ({ error: { message: response.statusText } }));
      throw new ApiError(
        error?.error?.code || 'UNKNOWN',
        error?.error?.message || response.statusText,
        response.status,
        error?.error?.correlation_id
      );
    }

    return response.json();
  }

  get<T>(path: string, options?: ApiOptions) {
    return this.request<T>(path, { ...options, method: 'GET' });
  }

  post<T>(path: string, body?: unknown, options?: ApiOptions) {
    return this.request<T>(path, { ...options, method: 'POST', body: body ? JSON.stringify(body) : undefined });
  }

  patch<T>(path: string, body?: unknown, options?: ApiOptions) {
    return this.request<T>(path, { ...options, method: 'PATCH', body: body ? JSON.stringify(body) : undefined });
  }

  delete<T>(path: string, options?: ApiOptions) {
    return this.request<T>(path, { ...options, method: 'DELETE' });
  }

  /**
   * SSE chat stream for Knowledge. Calls onEvent for each parsed JSON payload.
   * Payload types: meta | token | done
   */
  async streamSse(
    path: string,
    body: unknown,
    onEvent: (event: Record<string, unknown>) => void,
    options?: ApiOptions,
  ): Promise<void> {
    const { userId, ...fetchOptions } = options || {};
    const response = await fetch(`${this.baseUrl}${path}`, {
      ...fetchOptions,
      method: 'POST',
      headers: this.authHeaders(userId, true),
      body: body ? JSON.stringify(body) : undefined,
    });

    if (response.status === 401) {
      this.handleUnauthorized();
    }

    if (!response.ok) {
      const error = await response.json().catch(() => ({ error: { message: response.statusText } }));
      throw new ApiError(
        error?.error?.code || 'UNKNOWN',
        error?.error?.message || response.statusText,
        response.status,
        error?.error?.correlation_id,
      );
    }

    if (!response.body) {
      throw new ApiError('STREAM', 'No response body for SSE stream', 500);
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const parts = buffer.split('\n\n');
      buffer = parts.pop() || '';
      for (const part of parts) {
        const line = part
          .split('\n')
          .map((l) => l.trim())
          .find((l) => l.startsWith('data: '));
        if (!line) continue;
        try {
          onEvent(JSON.parse(line.slice(6)));
        } catch {
          /* ignore malformed chunk */
        }
      }
    }
  }

  /** Binary download (knowledge PDFs, etc.). */
  async getBlob(path: string, options?: ApiOptions): Promise<Blob> {
    const { userId, ...fetchOptions } = options || {};
    const response = await fetch(`${this.baseUrl}${path}`, {
      ...fetchOptions,
      method: 'GET',
      headers: this.authHeaders(userId, false),
    });
    if (response.status === 401) {
      this.handleUnauthorized();
    }
    if (!response.ok) {
      const error = await response.json().catch(() => ({ error: { message: response.statusText } }));
      throw new ApiError(
        error?.error?.code || 'UNKNOWN',
        error?.error?.message || response.statusText,
        response.status,
        error?.error?.correlation_id
      );
    }
    return response.blob();
  }

  /** Multipart upload — do not set Content-Type (browser sets boundary). */
  async upload<T>(path: string, formData: FormData, options?: ApiOptions): Promise<T> {
    const { userId, ...fetchOptions } = options || {};
    const response = await fetch(`${this.baseUrl}${path}`, {
      ...fetchOptions,
      method: 'POST',
      headers: this.authHeaders(userId, false),
      body: formData,
    });

    if (response.status === 401) {
      this.handleUnauthorized();
    }

    if (!response.ok) {
      const error = await response.json().catch(() => ({ error: { message: response.statusText } }));
      throw new ApiError(
        error?.error?.code || 'UNKNOWN',
        error?.error?.message || response.statusText,
        response.status,
        error?.error?.correlation_id
      );
    }

    return response.json();
  }
}

export class ApiError extends Error {
  code: string;
  statusCode: number;
  correlationId?: string;

  constructor(code: string, message: string, statusCode: number, correlationId?: string) {
    super(message);
    this.code = code;
    this.statusCode = statusCode;
    this.correlationId = correlationId;
  }
}

export const api = new ApiClient(API_BASE);
export default api;
