"use client";

import { useState } from "react";

import { sendMessage } from "@/services/copilot";

import {
  ChatMessage,
  CopilotState,
} from "@/types/copilot";

export function useCopilot() {
  const [state, setState] = useState<CopilotState>({
    messages: [],
    loading: false,
    error: null,
  });

  async function sendUserMessage(content: string) {
    if (!content.trim()) return;

    const userMessage: ChatMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content,
      created_at: new Date().toISOString(),
    };

    setState((prev) => ({
      ...prev,
      loading: true,
      error: null,
      messages: [...prev.messages, userMessage],
    }));

    try {
      const response = await sendMessage({
        message: content,
      });

      setState((prev) => ({
        ...prev,
        loading: false,
        messages: [
          ...prev.messages,
          response.message,
        ],
      }));
    } catch (error) {
      setState((prev) => ({
        ...prev,
        loading: false,
        error:
          error instanceof Error
            ? error.message
            : "Something went wrong.",
      }));
    }
  }

  function clearChat() {
    setState({
      messages: [],
      loading: false,
      error: null,
    });
  }

  return {
    messages: state.messages,
    loading: state.loading,
    error: state.error,
    sendUserMessage,
    clearChat,
  };
}