export type MessageRole = "user" | "assistant";

export interface ChatMessage {
  id: string;
  role: MessageRole;
  content: string;
  created_at: string;
  turn_id?: number | null;
  version: number;
  version_count: number;
}

export interface ChatRequest {
  message: string;
  conversation_id?: number;
  edit_turn_id?: number;
}

export interface ChatResponse {
  conversation_id: number;
  message: ChatMessage;
  user_message?: ChatMessage;
}

export type ChatStreamEvent =
  | { type: "chunk"; content: string }
  | { type: "done"; response: ChatResponse }
  | { type: "error"; message: string };

export interface ConversationSummary {
  id: number;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface ConversationDetail extends ConversationSummary {
  messages: ChatMessage[];
}
