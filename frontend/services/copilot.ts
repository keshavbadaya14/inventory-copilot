import { api } from "@/lib/api";
import type {
  ChatRequest,
  ChatResponse,
  ConversationDetail,
  ConversationSummary,
} from "@/types/copilot";

const CLIENT_ID_STORAGE_KEY = "inventory-copilot-client-id";
const UUID_PATTERN =
  /^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;

function getClientId(): string {
  const storedId = window.localStorage.getItem(CLIENT_ID_STORAGE_KEY);
  if (storedId && UUID_PATTERN.test(storedId)) {
    return storedId;
  }

  const clientId = window.crypto.randomUUID();
  window.localStorage.setItem(CLIENT_ID_STORAGE_KEY, clientId);
  return clientId;
}

function copilotHeaders(): HeadersInit {
  return {
    "Content-Type": "application/json",
    "X-Copilot-Client-ID": getClientId(),
  };
}

export function sendMessage(request: ChatRequest): Promise<ChatResponse> {
  return api<ChatResponse>("/api/copilot/chat", {
    method: "POST",
    headers: copilotHeaders(),
    body: JSON.stringify(request),
  });
}

export function listConversations(): Promise<ConversationSummary[]> {
  return api<ConversationSummary[]>("/api/copilot/conversations", {
    headers: copilotHeaders(),
  });
}

export function createConversation(): Promise<ConversationSummary> {
  return api<ConversationSummary>("/api/copilot/conversations", {
    method: "POST",
    headers: copilotHeaders(),
  });
}

export function getConversation(
  conversationId: number,
): Promise<ConversationDetail> {
  return api<ConversationDetail>(
    `/api/copilot/conversations/${conversationId}`,
    {
      headers: copilotHeaders(),
    },
  );
}
