import AsyncStorage from "@react-native-async-storage/async-storage";
import { Platform } from "react-native";

/**
 * Base URL of the Django API.
 * - Web dev: "/api" is proxied by Metro (see metro.config.js) to the Django server,
 *   so the browser sees one origin and no CORS setup is needed in Django.
 * - Override with EXPO_PUBLIC_API_URL (e.g. http://192.168.1.10:8000/api) for
 *   native devices or a deployed backend.
 */
export const API_URL =
  process.env.EXPO_PUBLIC_API_URL ??
  (Platform.OS === "web" ? "/api" : "http://10.0.2.2:8000/api");

const ACCESS_KEY = "tasks.access";
const REFRESH_KEY = "tasks.refresh";

export type User = {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  created_at: string;
  updated_at: string;
  is_active: boolean;
};

export type Task = {
  id: number;
  title: string;
  description: string;
  completed: boolean;
  created_at: string;
  updated_at: string;
  user: User | null;
};

export type Paginated<T> = {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
};

export class ApiError extends Error {
  status: number;
  data: unknown;
  constructor(status: number, data: unknown) {
    super(formatError(data) || `Request failed (${status})`);
    this.status = status;
    this.data = data;
  }
}

/** Turn DRF error payloads ({detail}, {error}, {field: [msgs]}) into readable text. */
function formatError(data: unknown): string {
  if (!data) return "";
  if (typeof data === "string") return data;
  if (Array.isArray(data)) return data.map(formatError).join(" ");
  if (typeof data === "object") {
    const obj = data as Record<string, unknown>;
    if (typeof obj.detail === "string") return obj.detail;
    if (typeof obj.error === "string") return obj.error;
    return Object.entries(obj)
      .map(([k, v]) => {
        const msg = formatError(v);
        return k === "non_field_errors"
          ? msg
          : `${k.replace(/_/g, " ")}: ${msg}`;
      })
      .join("\n");
  }
  return String(data);
}

// ---------- token storage ----------

let accessToken: string | null = null;
let refreshToken: string | null = null;
let onAuthLost: (() => void) | null = null;

export async function loadTokens() {
  [accessToken, refreshToken] = await Promise.all([
    AsyncStorage.getItem(ACCESS_KEY),
    AsyncStorage.getItem(REFRESH_KEY),
  ]);
  return Boolean(accessToken || refreshToken);
}

async function saveTokens(access: string | null, refresh: string | null) {
  accessToken = access;
  refreshToken = refresh;
  await Promise.all([
    access
      ? AsyncStorage.setItem(ACCESS_KEY, access)
      : AsyncStorage.removeItem(ACCESS_KEY),
    refresh
      ? AsyncStorage.setItem(REFRESH_KEY, refresh)
      : AsyncStorage.removeItem(REFRESH_KEY),
  ]);
}

export function clearTokens() {
  return saveTokens(null, null);
}

export function setAuthLostHandler(fn: (() => void) | null) {
  onAuthLost = fn;
}

// The access token only lives 2 minutes, so refresh transparently.
// Refresh tokens rotate (and old ones are blacklisted), so make sure only one
// refresh request is in flight at a time.
let refreshing: Promise<boolean> | null = null;

function refreshAccessToken(): Promise<boolean> {
  if (!refreshToken) return Promise.resolve(false);
  if (!refreshing) {
    refreshing = (async () => {
      try {
        const res = await fetch(`${API_URL}/token/refresh/`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ refresh: refreshToken }),
        });
        if (!res.ok) return false;
        const data = await res.json();
        await saveTokens(data.access, data.refresh ?? refreshToken);
        return true;
      } catch {
        return false;
      } finally {
        refreshing = null;
      }
    })();
  }
  return refreshing;
}

// ---------- request helper ----------

type Options = { method?: string; body?: unknown; auth?: boolean };

export async function request<T>(
  path: string,
  opts: Options = {},
  retried = false,
): Promise<T> {
  const { method = "GET", body, auth = true } = opts;
  const headers: Record<string, string> = { Accept: "application/json" };
  if (body !== undefined) headers["Content-Type"] = "application/json";
  if (auth && accessToken) headers.Authorization = `Bearer ${accessToken}`;

  const res = await fetch(`${API_URL}${path}`, {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  if (res.status === 401 && auth && !retried) {
    if (await refreshAccessToken()) return request<T>(path, opts, true);
    await clearTokens();
    onAuthLost?.();
  }

  const text = await res.text();
  let data: unknown = null;
  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = text;
    }
  }
  if (!res.ok) throw new ApiError(res.status, data);
  return data as T;
}

// ---------- endpoints ----------

export async function login(email: string, password: string) {
  const data = await request<{ token: string; refresh: string }>("/login/", {
    method: "POST",
    body: { email, password },
    auth: false,
  });
  await saveTokens(data.token, data.refresh);
}

export type SignupInput = {
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  password: string;
};

export function signup(input: SignupInput) {
  return request<User>("/users/", { method: "POST", body: input, auth: false });
}

export async function getCurrentUser() {
  const { user_id } = await request<{ user_id: number }>("/protected/");
  return request<User>(`/users/${user_id}/`);
}

export type TaskQuery = {
  limit: number;
  offset: number;
  title?: string;
  completed?: boolean;
  ordering?: "created_at" | "-created_at";
};

export function listTasks(q: TaskQuery) {
  const params = new URLSearchParams({
    limit: String(q.limit),
    offset: String(q.offset),
  });
  if (q.title) params.set("title", q.title);
  if (q.completed !== undefined) params.set("completed", String(q.completed));
  if (q.ordering) params.set("ordering", q.ordering);
  return request<Paginated<Task>>(`/tasks/?${params}`);
}

export function createTask(input: {
  title: string;
  description: string;
  completed?: boolean;
}) {
  return request<Task>("/tasks/", { method: "POST", body: input });
}

export function updateTask(
  id: number,
  patch: Partial<Pick<Task, "title" | "description" | "completed">>,
) {
  return request<Task>(`/tasks/${id}/`, { method: "PATCH", body: patch });
}

export function deleteTask(id: number) {
  return request<null>(`/tasks/${id}/`, { method: "DELETE" });
}
