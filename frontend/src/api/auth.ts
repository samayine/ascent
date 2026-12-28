import { apiFetch, API_URL } from "./client"

export interface User {
  id: string;
  email: string;
  first_name: string;
  last_name: string;
  role: "candidate" | "employer" | "admin";
  is_active: boolean;
  created_at: string;
}

export interface Token {
  access_token: string;
  token_type: string;
}

export type Credentials = { email: string; password: string }
export type Registration = Credentials & Pick<User, "first_name" | "last_name"> & {
  role: "candidate" | "employer"
}

// Other tabs share the cookie. Serialize writes so two tabs cannot rotate it at once.
function withSessionLock<T>(operation: () => Promise<T>): Promise<T> {
  return navigator.locks ? navigator.locks.request("ascent-session", operation) : operation()
}

export const authApi = {
  register(data: Registration): Promise<User> {
    return apiFetch("/auth/register", { method: "POST", body: JSON.stringify(data) })
  },

  login({ email, password }: Credentials): Promise<Token> {
    return withSessionLock(() => apiFetch<Token>("/auth/login", {
      method: "POST",
      credentials: "include",
      body: new URLSearchParams({ username: email, password }),
    }))
  },

  refresh(): Promise<Token> {
    return withSessionLock(() => apiFetch<Token>("/auth/refresh", { method: "POST", credentials: "include" }))
  },

  logout(): Promise<void> {
    return withSessionLock(() => apiFetch<void>("/auth/logout", { method: "POST", credentials: "include" }))
  },

  oauthSession(): Promise<Token> {
    return apiFetch("/auth/oauth/session", { method: "POST", credentials: "include" })
  },

  getMe(token: string): Promise<User> {
    return apiFetch("/auth/me", {}, token)
  },

  getOAuthUrl(provider: "google" | "github", role: string = "candidate"): string {
    return `${API_URL}/auth/oauth/${provider}/authorize?role=${encodeURIComponent(role)}`;
  },
};
