const API_BASE = (
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1"
).replace(/\/+$/, "");

const TOKEN_KEY = "godase_ai_admin_token";
const USER_KEY = "godase_ai_admin_user";

export interface AdminUserInfo {
  id: string;
  email: string;
  full_name: string;
  role: "super_admin" | "manager" | "support_agent" | "knowledge_manager";
  is_active: boolean;
  last_login_at: string | null;
  created_at: string;
}

export function getStoredToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(TOKEN_KEY);
}

export function getStoredUser(): AdminUserInfo | null {
  if (typeof window === "undefined") return null;
  const raw = localStorage.getItem(USER_KEY);
  if (!raw) return null;
  try {
    return JSON.parse(raw) as AdminUserInfo;
  } catch {
    return null;
  }
}

export function saveAuthSession(token: string, user: AdminUserInfo): void {
  localStorage.setItem(TOKEN_KEY, token);
  localStorage.setItem(USER_KEY, JSON.stringify(user));
}

export function clearAuthSession(): void {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(USER_KEY);
}

async function apiFetch<T>(path: string, init: RequestInit = {}): Promise<T> {
  const token = getStoredToken();
  const headers = new Headers(init.headers || {});
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  if (!(init.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  const res = await fetch(`${API_BASE}${path}`, { ...init, headers });
  if (res.status === 401) {
    clearAuthSession();
    if (typeof window !== "undefined" && !window.location.pathname.endsWith("/login")) {
      window.location.assign("/admin/login");
    }
    throw new Error("UNAUTHORIZED");
  }
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || `Request failed (${res.status})`);
  }
  const ct = res.headers.get("content-type") || "";
  if (ct.includes("text/csv")) {
    return (await res.text()) as unknown as T;
  }
  return (await res.json()) as T;
}

export const adminApi = {
  login: (email: string, password: string) =>
    apiFetch<{ access_token: string; expires_in: number; user: AdminUserInfo }>(
      "/admin/auth/login",
      { method: "POST", body: JSON.stringify({ email, password }) }
    ),

  logout: () => apiFetch("/admin/auth/logout", { method: "POST" }),
  me: () => apiFetch<AdminUserInfo>("/admin/auth/me"),

  getDashboard: (includeDemo: boolean) =>
    apiFetch<any>(`/admin/dashboard?include_demo=${includeDemo}`),

  getAnalytics: (days: number, includeDemo: boolean) =>
    apiFetch<any>(`/admin/analytics?days=${days}&include_demo=${includeDemo}`),

  listLeads: (params: {
    search?: string;
    status?: string;
    priority?: string;
    includeDemo?: boolean;
    page?: number;
  }) => {
    const qs = new URLSearchParams();
    if (params.search) qs.set("search", params.search);
    if (params.status) qs.set("status", params.status);
    if (params.priority) qs.set("priority", params.priority);
    qs.set("include_demo", String(Boolean(params.includeDemo)));
    qs.set("page", String(params.page || 1));
    return apiFetch<{ total: number; page: number; page_size: number; items: any[] }>(
      `/admin/leads?${qs.toString()}`
    );
  },

  getLeadDetail: (id: string) => apiFetch<any>(`/admin/leads/${id}`),

  updateLead: (id: string, body: Record<string, any>) =>
    apiFetch<any>(`/admin/leads/${id}`, {
      method: "PATCH",
      body: JSON.stringify(body),
    }),

  exportLeadsCsv: (includeDemo: boolean) =>
    apiFetch<string>(`/admin/leads/export?include_demo=${includeDemo}`),

  listConversations: (params: { language?: string; includeDemo?: boolean; page?: number }) => {
    const qs = new URLSearchParams();
    if (params.language) qs.set("language", params.language);
    qs.set("include_demo", String(Boolean(params.includeDemo)));
    qs.set("page", String(params.page || 1));
    return apiFetch<{ total: number; page: number; page_size: number; items: any[] }>(
      `/admin/conversations?${qs.toString()}`
    );
  },

  getConversationDetail: (id: string) => apiFetch<any>(`/admin/conversations/${id}`),

  listHandoffs: (status?: string, includeDemo = false) => {
    const qs = new URLSearchParams();
    if (status) qs.set("status", status);
    qs.set("include_demo", String(includeDemo));
    return apiFetch<any[]>(`/admin/handoffs?${qs.toString()}`);
  },

  updateHandoff: (id: string, body: Record<string, any>) =>
    apiFetch<any>(`/admin/handoffs/${id}`, {
      method: "PATCH",
      body: JSON.stringify(body),
    }),

  listDocuments: () => apiFetch<any[]>("/admin/documents"),

  uploadDocument: (formData: FormData) =>
    apiFetch<any>("/admin/documents", { method: "POST", body: formData }),

  addWebsiteDocument: (body: {
    title: string;
    url: string;
    category: string;
    verification_status: string;
  }) =>
    apiFetch<any>("/admin/documents/website", {
      method: "POST",
      body: JSON.stringify(body),
    }),

  reindexDocument: (id: string) =>
    apiFetch<any>(`/admin/documents/${id}/reindex`, { method: "POST" }),

  toggleDocument: (id: string, is_active: boolean) =>
    apiFetch<any>(`/admin/documents/${id}`, {
      method: "PATCH",
      body: JSON.stringify({ is_active }),
    }),

  deleteDocument: (id: string) =>
    apiFetch<any>(`/admin/documents/${id}`, { method: "DELETE" }),

  listFaqs: (language?: string) =>
    apiFetch<any[]>(`/admin/faqs${language ? `?language=${language}` : ""}`),

  createFaq: (body: Record<string, any>) =>
    apiFetch<any>("/admin/faqs", { method: "POST", body: JSON.stringify(body) }),

  updateFaq: (id: string, body: Record<string, any>) =>
    apiFetch<any>(`/admin/faqs/${id}`, { method: "PATCH", body: JSON.stringify(body) }),

  deleteFaq: (id: string) => apiFetch<any>(`/admin/faqs/${id}`, { method: "DELETE" }),

  getSettings: () => apiFetch<any>("/admin/settings"),

  updateSettings: (body: Record<string, any>) =>
    apiFetch<any>("/admin/settings", { method: "PATCH", body: JSON.stringify(body) }),

  listUsers: () => apiFetch<AdminUserInfo[]>("/admin/users"),

  createUser: (body: Record<string, any>) =>
    apiFetch<AdminUserInfo>("/admin/users", { method: "POST", body: JSON.stringify(body) }),

  updateUser: (id: string, body: Record<string, any>) =>
    apiFetch<AdminUserInfo>(`/admin/users/${id}`, { method: "PATCH", body: JSON.stringify(body) }),

  runRetentionPurge: () => apiFetch<any>("/admin/retention/purge", { method: "POST" }),

  listAuditLogs: (limit = 50) => apiFetch<any[]>(`/admin/audit-logs?limit=${limit}`),
};
