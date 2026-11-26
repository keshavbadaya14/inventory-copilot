import axios from "axios";

import {
  clearAccessToken,
  getAccessToken,
} from "@/lib/auth-token";

export const api = axios.create({
  baseURL:
    process.env.NEXT_PUBLIC_API_URL ??
    "http://localhost:8000",
});

api.interceptors.request.use((config) => {
  const token = getAccessToken();
  if (token) {
    config.headers.set("Authorization", `Bearer ${token}`);
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error: unknown) => {
    if (
      axios.isAxiosError(error) &&
      error.response?.status === 401 &&
      !error.config?.url?.startsWith("/auth/") &&
      typeof window !== "undefined"
    ) {
      clearAccessToken();
      window.location.assign("/login");
    }
    return Promise.reject(error);
  },
);