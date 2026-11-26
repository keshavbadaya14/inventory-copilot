"use client";

import { useEffect, useRef } from "react";
import { Bot, MessageSquare, Plus, Sparkles, X } from "lucide-react";

import { useCopilot } from "@/hooks/use-copilot";
import ChatInput from "./ChatInput";
import ChatMessage from "./ChatMessage";
import SuggestedQuestions from "./SuggestedQuestions";

export default function ChatWindow() {
  const {
    messages,
    conversations,
    activeConversationId,
    loading,
    loadingHistory,
    error,
    sendUserMessage,
    editUserMessage,
    selectPromptVersion,
    startNewChat,
    selectConversation,
    deleteConversation,
  } = useCopilot();

  const bottomRef = useRef<HTMLDivElement>(null);
  const lastMessage = messages[messages.length - 1];
  const waitingForFirstToken =
    loading &&
    lastMessage?.role === "assistant" &&
    lastMessage.content.length === 0;

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  return (
    <div className="grid gap-4 lg:grid-cols-[240px_minmax(0,1fr)]">
      <aside className="flex max-h-48 flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm lg:max-h-[680px]">
        <div className="flex items-center justify-between gap-2 border-b border-slate-200 px-4 py-4">
          <h2 className="text-sm font-semibold text-slate-900">Saved chats</h2>
          <button
            type="button"
            onClick={() => void startNewChat()}
            disabled={loading || loadingHistory}
            className="inline-flex shrink-0 items-center gap-1.5 rounded-lg bg-blue-600 px-2.5 py-2 text-xs font-medium text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Plus size={15} aria-hidden="true" />
            New chat
          </button>
        </div>
        <nav
          aria-label="Saved conversations"
          className="flex-1 space-y-1 overflow-y-auto p-2"
        >
          {loadingHistory && conversations.length === 0 ? (
            <p className="px-3 py-2 text-sm text-slate-500">
              Loading saved chats…
            </p>
          ) : conversations.length === 0 ? (
            <p className="px-3 py-2 text-sm text-slate-500">
              Your conversations will appear here.
            </p>
          ) : (
            conversations.map((conversation) => (
              <div
                key={conversation.id}
                className={`flex items-center gap-1 rounded-lg pr-1 ${
                  conversation.id === activeConversationId
                    ? "bg-blue-50"
                    : "hover:bg-slate-100"
                }`}
              >
                <button
                  type="button"
                  onClick={() => void selectConversation(conversation.id)}
                  disabled={loading || loadingHistory}
                  aria-pressed={conversation.id === activeConversationId}
                  className={`flex min-w-0 flex-1 items-center gap-2 rounded-lg px-3 py-2.5 text-left text-sm transition disabled:cursor-not-allowed disabled:opacity-50 ${
                    conversation.id === activeConversationId
                      ? "font-medium text-blue-800"
                      : "text-slate-600"
                  }`}
                >
                  <MessageSquare
                    size={15}
                    aria-hidden="true"
                    className="shrink-0"
                  />
                  <span className="truncate">{conversation.title}</span>
                </button>
                <button
                  type="button"
                  onClick={() => {
                    if (
                      window.confirm(
                        `Delete "${conversation.title}"? This cannot be undone.`,
                      )
                    ) {
                      void deleteConversation(conversation.id);
                    }
                  }}
                  disabled={loading || loadingHistory}
                  aria-label={`Delete ${conversation.title}`}
                  title="Delete chat"
                  className="rounded-md p-1.5 text-slate-400 transition hover:bg-red-100 hover:text-red-600 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  <X size={15} aria-hidden="true" />
                </button>
              </div>
            ))
          )}
        </nav>
      </aside>

      <section className="flex h-[min(680px,calc(100dvh-230px))] min-h-[480px] flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
      <header className="flex items-center justify-between gap-4 border-b border-slate-200 px-5 py-4 sm:px-6">
        <div className="flex min-w-0 items-center gap-3">
          <div className="flex size-10 shrink-0 items-center justify-center rounded-xl bg-blue-600 text-white shadow-sm">
            <Bot size={21} aria-hidden="true" />
          </div>
          <div className="min-w-0">
            <h2 className="font-semibold text-slate-900">
              Inventory assistant
            </h2>
            <p className="truncate text-sm text-slate-500">
              Answers grounded in your inventory data
            </p>
          </div>
        </div>

        <button
          type="button"
          onClick={() => void startNewChat()}
          disabled={loading || loadingHistory}
          className="inline-flex shrink-0 items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium text-slate-600 transition hover:bg-slate-100 hover:text-slate-900 disabled:cursor-not-allowed disabled:opacity-50"
          aria-label="Start a new chat"
        >
          <Plus size={16} aria-hidden="true" />
          <span className="hidden sm:inline">New chat</span>
        </button>
      </header>

      <div
        className="flex-1 space-y-5 overflow-y-auto bg-slate-50/70 px-4 py-5 sm:px-6"
        aria-live="polite"
        aria-relevant="additions text"
      >
        {loadingHistory && messages.length === 0 ? (
          <div className="flex h-full items-center justify-center text-sm text-slate-500">
            Loading your saved conversation…
          </div>
        ) : messages.length === 0 ? (
          <div className="flex min-h-full flex-col justify-center py-4">
            <div className="mx-auto mb-7 max-w-xl text-center">
              <div className="mx-auto mb-4 flex size-14 items-center justify-center rounded-2xl bg-blue-100 text-blue-700">
                <Sparkles size={26} aria-hidden="true" />
              </div>
              <h3 className="text-xl font-semibold text-slate-900">
                What would you like to know?
              </h3>
              <p className="mt-2 text-sm leading-6 text-slate-600">
                Ask in your own words. I can check current stock, flag risks,
                and find products or warehouses.
              </p>
            </div>
            <SuggestedQuestions
              onSelect={sendUserMessage}
              disabled={loading || loadingHistory}
            />
          </div>
        ) : (
          <>
            {messages
              .filter((message) => !waitingForFirstToken || message.content)
              .map((message) => (
                <ChatMessage
                  key={message.id}
                  message={message}
                  disabled={loading || loadingHistory}
                  onEditPrompt={(turnId, content) =>
                    void editUserMessage(turnId, content)
                  }
                  onSelectVersion={(turnId, versionNumber) =>
                    void selectPromptVersion(turnId, versionNumber)
                  }
                />
              ))}

            {loading && waitingForFirstToken && (
              <div className="flex items-center gap-3" role="status">
                <div className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-blue-600 text-white">
                  <Bot size={18} aria-hidden="true" />
                </div>
                <div className="rounded-2xl rounded-tl-md border border-slate-200 bg-white px-4 py-3 text-sm text-slate-500 shadow-sm">
                  Checking that for you…
                </div>
              </div>
            )}

          </>
        )}
        {error && (
          <div
            className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800"
            role="alert"
          >
            <p className="font-medium">I couldn’t complete that request.</p>
            <p className="mt-1">{error}</p>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      <ChatInput
        loading={loading || loadingHistory}
        onSend={sendUserMessage}
      />
      </section>
    </div>
  );
}
