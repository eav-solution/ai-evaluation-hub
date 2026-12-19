"use client";

const TOKEN_KEY = "evalhub_token";

export function getToken() {
  return typeof window === "undefined" ? null : localStorage.getItem(TOKEN_KEY);
}

export function setToken(token: string) {
  localStorage.setItem(TOKEN_KEY, token);
}

export function clearToken() {
  localStorage.removeItem(TOKEN_KEY);
}

// FastAPI sends a string detail, or a list of {loc, msg} for validation errors.
export function errorDetail(detail: unknown, status: number): string {
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail) && detail.length) {
    return detail
      .map((item: {loc?: unknown[]; msg?: string}) => {
        const where = (item.loc ?? []).filter((part) => part !== "body").join(".");
        return where ? `${where}: ${item.msg}` : String(item.msg);
      })
      .join("; ");
  }
  return `Request failed (${status})`;
}

export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  const token = getToken();
  if (token) headers.set("Authorization", `Bearer ${token}`);
  if (init.body && !(init.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }
  const response = await fetch(path, {...init, headers});
  if (response.status === 401 && !path.startsWith("/api/auth/") && typeof window !== "undefined") {
    // Signed out or expired session: go to sign-in instead of showing the raw error.
    window.location.assign("/login");
  }
  if (!response.ok) {
    const payload = await response.json().catch(() => null);
    throw new Error(errorDetail(payload?.detail, response.status));
  }
  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}

export async function download(path: string, filename: string) {
  const response = await fetch(path, {
    headers: {Authorization: `Bearer ${getToken() ?? ""}`},
  });
  if (!response.ok) {
    const payload = await response.json().catch(() => null);
    throw new Error(`Download failed: ${errorDetail(payload?.detail, response.status)}`);
  }
  const url = URL.createObjectURL(await response.blob());
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
  // Browsers read the blob after click() returns; revoking at once can cancel
  // the download. 40 s is the delay FileSaver.js settled on.
  setTimeout(() => URL.revokeObjectURL(url), 40_000);
}
