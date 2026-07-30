// Message sender
export type MessageRole = "user" | "assistant";

// Individual chat message
export interface ChatMessage {
  id: string;

  role: MessageRole;

  content: string;

  created_at: string;
}

// Chat request sent to backend
export interface ChatRequest {
  message: string;
}

// Response returned by backend
export interface ChatResponse {
  message: ChatMessage;
}

// Suggested questions shown on empty state
export interface SuggestedQuestion {
  id: string;

  label: string;

  prompt: string;
}

// Complete chat state
export interface CopilotState {
  messages: ChatMessage[];

  loading: boolean;

  error: string | null;
}