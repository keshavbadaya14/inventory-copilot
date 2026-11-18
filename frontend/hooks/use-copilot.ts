"use client";

import { useCallback, useEffect, useRef, useState } from "react";

import {
  createConversation,
  getConversation,
  listConversations,
  sendMessage,
} from "@/services/copilot";
import type {
  ChatMessage,
  ConversationSummary,
} from "@/types/copilot";

export function useCopilot() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [conversations, setConversations] = useState<ConversationSummary[]>([]);
  const [activeConversationId, setActiveConversationId] = useState<number | null>(
    null,
  );
  const [loading, setLoading] = useState(false);
  const [loadingHistory, setLoadingHistory] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const requestInFlight = useRef(false);

  useEffect(() => {
    let cancelled = false;

    async function restoreLatestConversation() {
      try {
        const savedConversations = await listConversations();
        if (cancelled) return;
        setConversations(savedConversations);

        const latest = savedConversations[0];
        if (latest) {
          const conversation = await getConversation(latest.id);
          if (cancelled) return;
          setActiveConversationId(conversation.id);
          setMessages(conversation.messages);
        }
      } catch (requestError) {
        if (!cancelled) {
          setError(
            requestError instanceof Error
              ? requestError.message
              : "Could not load saved conversations.",
          );
        }
      } finally {
        if (!cancelled) setLoadingHistory(false);
      }
    }

    void restoreLatestConversation();
    return () => {
      cancelled = true;
    };
  }, []);

  const sendUserMessage = useCallback(async (content: string) => {
    const text = content.trim();
    if (!text || requestInFlight.current) return;

    requestInFlight.current = true;
    setLoading(true);
    setError(null);
    setMessages((current) => [
      ...current,
      {
        id: crypto.randomUUID(),
        role: "user",
        content: text,
        created_at: new Date().toISOString(),
      },
    ]);

    try {
      let conversationId = activeConversationId;
      if (conversationId === null) {
        const conversation = await createConversation();
        conversationId = conversation.id;
        setActiveConversationId(conversation.id);
        setConversations((current) => [conversation, ...current]);
      }

      const response = await sendMessage({
        message: text,
        conversation_id: conversationId,
      });
      setMessages((current) => [...current, response.message]);
      setConversations((current) =>
        current
          .map((conversation) =>
            conversation.id === response.conversation_id
              ? {
                  ...conversation,
                  title:
                    messages.length === 0
                      ? text.slice(0, 200)
                      : conversation.title,
                  updated_at: new Date().toISOString(),
                }
              : conversation,
          )
          .sort((first, second) =>
            second.updated_at.localeCompare(first.updated_at),
          ),
      );
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "An unexpected error occurred.",
      );
    } finally {
      requestInFlight.current = false;
      setLoading(false);
    }
  }, [activeConversationId, messages.length]);

  const startNewChat = useCallback(async () => {
    if (requestInFlight.current) return;
    requestInFlight.current = true;
    setLoadingHistory(true);
    setError(null);

    try {
      const conversation = await createConversation();
      setConversations((current) => [conversation, ...current]);
      setActiveConversationId(conversation.id);
      setMessages([]);
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Could not create a new conversation.",
      );
    } finally {
      requestInFlight.current = false;
      setLoadingHistory(false);
    }
  }, []);

  const selectConversation = useCallback(async (conversationId: number) => {
    if (requestInFlight.current || conversationId === activeConversationId) {
      return;
    }

    requestInFlight.current = true;
    setLoadingHistory(true);
    setError(null);
    try {
      const conversation = await getConversation(conversationId);
      setActiveConversationId(conversation.id);
      setMessages(conversation.messages);
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Could not load this conversation.",
      );
    } finally {
      requestInFlight.current = false;
      setLoadingHistory(false);
    }
  }, [activeConversationId]);

  return {
    messages,
    conversations,
    activeConversationId,
    loading,
    loadingHistory,
    error,
    sendUserMessage,
    startNewChat,
    selectConversation,
  };
}
