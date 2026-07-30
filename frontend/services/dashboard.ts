import { api } from "@/lib/api";

import { Dashboard } from "@/types/dashboard";

export function getDashboard() {
  return api<Dashboard>("/dashboard");
}