export interface OfficerProfile {
  display_name: string;
  avatar_url: string | null;
  preferences: Record<string, unknown>;
}

export interface OfficerSession {
  id: number;
  username: string;
  role: "analyst" | "admin";
  profile: OfficerProfile;
}

export interface AuthContext {
  readonly user: OfficerSession | null;
  readonly token: string | null;
  login: (username: string, password: string) => Promise<void>;
  restoreSession: () => Promise<OfficerSession | null>;
  logout: () => Promise<void>;
}

const SESSION_STORAGE_KEY = "cyberpatrol_access_token";

export function localApiBaseUrl(): string {
  return import.meta.env["VITE_CYBERPATROL_API_URL"]?.trim() || "http://127.0.0.1:8000";
}

function isOfficerSession(value: unknown): value is OfficerSession {
  if (typeof value !== "object" || value === null || !("id" in value) || !("username" in value) || !("role" in value) || !("profile" in value)) return false;
  if (typeof value.id !== "number" || typeof value.username !== "string" || (value.role !== "admin" && value.role !== "analyst")) return false;
  const profile = value.profile;
  return typeof profile === "object" && profile !== null && "display_name" in profile && typeof profile.display_name === "string" && "preferences" in profile && typeof profile.preferences === "object" && profile.preferences !== null;
}

function readErrorMessage(value: unknown, fallback: string): string {
  if (typeof value !== "object" || value === null || !("detail" in value) || typeof value.detail !== "string") return fallback;
  return value.detail;
}

export function createLocalAuth(): AuthContext {
  let currentToken: string | null = null;
  let currentUser: OfficerSession | null = null;

  const clearSession = () => {
    currentToken = null;
    currentUser = null;
    if (typeof window !== "undefined") window.sessionStorage.removeItem(SESSION_STORAGE_KEY);
  };

  const request = async (path: string, init?: RequestInit): Promise<Response> => {
    if (currentToken === null) throw new Error("Sign in required");
    const headers = new Headers(init?.headers);
    headers.set("Authorization", `Bearer ${currentToken}`);
    return fetch(`${localApiBaseUrl()}${path}`, { ...init, headers });
  };

  return {
    get user() { return currentUser; },
    get token() { return currentToken; },
    async login(username, password) {
      const response = await fetch(`${localApiBaseUrl()}/api/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password }),
      });
      const payload: unknown = await response.json().catch(() => null);
      if (!response.ok || typeof payload !== "object" || payload === null || !("access_token" in payload) || typeof payload.access_token !== "string" || !("user" in payload) || !isOfficerSession(payload.user)) {
        throw new Error(readErrorMessage(payload, "Sign-in failed. Check your account and local API."));
      }
      currentToken = payload.access_token;
      currentUser = payload.user;
      if (typeof window !== "undefined") window.sessionStorage.setItem(SESSION_STORAGE_KEY, payload.access_token);
    },
    async restoreSession() {
      if (currentUser !== null) return currentUser;
      if (typeof window === "undefined") return null;
      const storedToken = window.sessionStorage.getItem(SESSION_STORAGE_KEY);
      if (storedToken === null) return null;
      currentToken = storedToken;
      let response: Response;
      try {
        response = await request("/api/auth/me", { cache: "no-store" });
      } catch {
        return null;
      }
      if (!response.ok) {
        if (response.status === 401) clearSession();
        return null;
      }
      const payload: unknown = await response.json().catch(() => null);
      if (!isOfficerSession(payload)) {
        clearSession();
        return null;
      }
      currentUser = payload;
      return currentUser;
    },
    async logout() {
      try {
        if (currentToken !== null) await request("/api/auth/logout", { method: "POST" });
      } finally {
        clearSession();
      }
    },
  };
}

export async function authorizedRequest(token: string, path: string, init?: RequestInit): Promise<Response> {
  const headers = new Headers(init?.headers);
  headers.set("Authorization", `Bearer ${token}`);
  return fetch(`${localApiBaseUrl()}${path}`, { ...init, headers, cache: "no-store" });
}

export function configErrorMessage(value: unknown, fallback: string): string {
  return readErrorMessage(value, fallback);
}
