"use client";

import { useCallback, useEffect, useRef, useState } from "react";

import {
  createConversation,
  deleteConversation as deleteConversationRequest,
  getConversation,
  listConversations,
  sendMessage,
  selectTurnVersion as selectTurnVersionRequest,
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
    const userMessageId = crypto.randomUUID();
    const assistantMessageId = crypto.randomUUID();
    setMessages((current) => [
      ...current,
      {
        id: userMessageId,
        role: "user",
        content: text,
        created_at: new Date().toISOString(),
        version: 1,
        version_count: 1,
      },
      {
        id: assistantMessageId,
        role: "assistant",
        content: "",
        created_at: new Date().toISOString(),
        version: 1,
        version_count: 1,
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

      const response = await sendMessage(
        {
          message: text,
          conversation_id: conversationId,
        },
        (chunk) => {
          setMessages((current) =>
            current.map((message) =>
              message.id === assistantMessageId
                ? { ...message, content: message.content + chunk }
                : message,
            ),
          );
        },
      );
      setMessages((current) =>
        current.map((message) =>
          message.id === userMessageId && response.user_message
            ? response.user_message
            : message.id === assistantMessageId
              ? response.message
              : message,
        ),
      );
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
      setMessages((current) =>
        current.filter((message) => message.id !== assistantMessageId),
      );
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

  const editUserMessage = useCallback(async (
    turnId: number,
    content: string,
  ) => {
    const text = content.trim();
    const userMessage = messages.find(
      (message) => message.role === "user" && message.turn_id === turnId,
    );
    if (
      !text ||
      !userMessage ||
      activeConversationId === null ||
      requestInFlight.current
    ) {
      return;
    }

    requestInFlight.current = true;
    setLoading(true);
    setError(null);
    const previousMessages = messages;
    const assistantMessageId = crypto.randomUUID();
    setMessages((current) => {
      const index = current.findIndex((message) => message.id === userMessage.id);
      if (index < 0) return current;
      return [
        ...current.slice(0, index),
        { ...current[index], content: text },
        {
          id: assistantMessageId,
          role: "assistant",
          content: "",
          created_at: new Date().toISOString(),
          version: 1,
          version_count: 1,
        },
      ];
    });

    try {
      const response = await sendMessage(
        {
          message: text,
          conversation_id: activeConversationId,
          edit_turn_id: turnId,
        },
        (chunk) => {
          setMessages((current) =>
            current.map((message) =>
              message.id === assistantMessageId
                ? { ...message, content: message.content + chunk }
                : message,
            ),
          );
        },
      );
      setMessages((current) => {
        const index = current.findIndex(
          (message) => message.id === userMessage.id,
        );
        if (index < 0) return current;
        return [
          ...current.slice(0, index),
          response.user_message ?? { ...userMessage, content: text },
          response.message,
        ];
      });
      setConversations((current) =>
        current
          .map((conversation) =>
            conversation.id === response.conversation_id
              ? { ...conversation, updated_at: new Date().toISOString() }
              : conversation,
          )
          .sort((first, second) =>
            second.updated_at.localeCompare(first.updated_at),
          ),
      );
    } catch (requestError) {
      setMessages(previousMessages);
      setError(
        requestError instanceof Error
          ? requestError.message
          : "An unexpected error occurred.",
      );
    } finally {
      requestInFlight.current = false;
      setLoading(false);
    }
  }, [activeConversationId, messages]);

  const selectPromptVersion = useCallback(async (
    turnId: number,
    versionNumber: number,
  ) => {
    if (activeConversationId === null || requestInFlight.current) return;

    requestInFlight.current = true;
    setLoadingHistory(true);
    setError(null);
    try {
      const conversation = await selectTurnVersionRequest(
        activeConversationId,
        turnId,
        versionNumber,
      );
      setMessages(conversation.messages);
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Could not switch to that prompt version.",
      );
    } finally {
      requestInFlight.current = false;
      setLoadingHistory(false);
    }
  }, [activeConversationId]);

  const removeConversation = useCallback(async (conversationId: number) => {
    if (requestInFlight.current) return;

    requestInFlight.current = true;
    setLoadingHistory(true);
    setError(null);
    try {
      await deleteConversationRequest(conversationId);
      setConversations((current) =>
        current.filter((conversation) => conversation.id !== conversationId),
      );
      if (activeConversationId === conversationId) {
        setActiveConversationId(null);
        setMessages([]);
      }
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Could not delete this conversation.",
      );
    } finally {
      requestInFlight.current = false;
      setLoadingHistory(false);
    }
  }, [activeConversationId]);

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
    editUserMessage,
    selectPromptVersion,
    deleteConversation: removeConversation,
  };
}
