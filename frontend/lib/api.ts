import {
  clearAccessToken,
  getAccessToken,
} from "@/lib/auth-token";

export const API_URL =
  process.env.NEXT_PUBLIC_API_URL ||
  "http://localhost:8000";

export async function api<T>(
  endpoint: string,
  options?: RequestInit
): Promise<T> {
  const headers = new Headers(options?.headers);
  if (!headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  const token = getAccessToken();
  if (token && !headers.has("Authorization")) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(
    `${API_URL}${endpoint}`,
    {
      ...options,
      headers,
    }
  );

  if (!response.ok) {
    if (
      response.status === 401 &&
      !endpoint.startsWith("/auth/") &&
      typeof window !== "undefined"
    ) {
      clearAccessToken();
      window.location.assign("/login");
    }

    let message = "Something went wrong.";

    try {
      const error = await response.json();

      message =
        error.detail ||
        error.message ||
        message;

    } catch {
      // Ignore if response isn't JSON
    }

    throw new Error(message);
  }

  // 204 No Content
  if (response.status === 204) {
    return undefined as T;
  }

  return response.json();
}