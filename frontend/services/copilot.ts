import { api } from "@/lib/api";

import {
  ChatRequest,
  ChatResponse,
} from "@/types/copilot";

/**
 * Send a message to the AI Copilot
 */
export async function sendMessage(
  request: ChatRequest
): Promise<ChatResponse> {
  return api<ChatResponse>(
    "/api/copilot/chat",
    {
      method: "POST",
      body: JSON.stringify(request),
    }
  );
}