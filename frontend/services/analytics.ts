import { api } from "@/lib/api";

import { AnalyticsResponse } from "@/types/analytics";

export function getAnalytics() {
  return api<AnalyticsResponse>("/analytics");
}