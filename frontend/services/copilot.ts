import { API_URL, api } from "@/lib/api";
import {
  clearAccessToken,
  getAccessToken,
} from "@/lib/auth-token";
import type {
  ChatRequest,
  ChatResponse,
  ChatStreamEvent,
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
  const token = getAccessToken();
  return {
    "Content-Type": "application/json",
    "X-Copilot-Client-ID": getClientId(),
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  };
}

export async function sendMessage(
  request: ChatRequest,
  onChunk: (content: string) => void,
): Promise<ChatResponse> {
  const response = await fetch(
    `${API_URL}/api/copilot/chat/stream`,
    {
      method: "POST",
      headers: copilotHeaders(),
      body: JSON.stringify(request),
    },
  );

  if (!response.ok) {
    if (response.status === 401) {
      clearAccessToken();
      window.location.assign("/login");
    }
    let message = "Something went wrong.";
    try {
      const error = await response.json();
      message = error.detail || error.message || message;
    } catch {
      // The response may not contain JSON.
    }
    throw new Error(message);
  }

  if (!response.body) {
    throw new Error("The copilot response could not be streamed.");
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  let result: ChatResponse | undefined;

  function processLine(line: string) {
    if (!line.trim()) return;

    const event = JSON.parse(line) as ChatStreamEvent;
    if (event.type === "chunk") {
      onChunk(event.content);
    } else if (event.type === "done") {
      result = event.response;
    } else {
      throw new Error(event.message);
    }
  }

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    let newlineIndex = buffer.indexOf("\n");
    while (newlineIndex !== -1) {
      processLine(buffer.slice(0, newlineIndex));
      buffer = buffer.slice(newlineIndex + 1);
      newlineIndex = buffer.indexOf("\n");
    }
  }

  buffer += decoder.decode();
  processLine(buffer);
  if (!result) {
    throw new Error("The copilot response ended before it was complete.");
  }
  return result;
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

export function selectTurnVersion(
  conversationId: number,
  turnId: number,
  versionNumber: number,
): Promise<ConversationDetail> {
  return api<ConversationDetail>(
    `/api/copilot/conversations/${conversationId}/turns/${turnId}/versions/${versionNumber}/select`,
    {
      method: "POST",
      headers: copilotHeaders(),
    },
  );
}

export function deleteConversation(
  conversationId: number,
): Promise<void> {
  return api<void>(`/api/copilot/conversations/${conversationId}`, {
    method: "DELETE",
    headers: copilotHeaders(),
  });
}
