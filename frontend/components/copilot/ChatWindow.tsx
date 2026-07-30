"use client";

import { useEffect, useRef } from "react";

import { Bot } from "lucide-react";

import { useCopilot } from "@/hooks/use-copilot";

import ChatInput from "./ChatInput";
import ChatMessage from "./ChatMessage";
import SuggestedQuestions from "./SuggestedQuestions";

export default function ChatWindow() {
  const {
    messages,
    loading,
    error,
    sendUserMessage,
  } = useCopilot();

  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages, loading]);

  return (
    <div className="flex h-[calc(100vh-180px)] flex-col overflow-hidden rounded-xl border bg-white shadow-sm">
      {/* Header */}
      <div className="flex items-center gap-3 border-b px-6 py-4">
        <div className="rounded-full bg-blue-600 p-2 text-white">
          <Bot size={20} />
        </div>

        <div>
          <h2 className="text-lg font-semibold">
            AI Inventory Copilot
          </h2>

          <p className="text-sm text-muted-foreground">
            Ask anything about your inventory, products, warehouses, or analytics.
          </p>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 space-y-4 overflow-y-auto bg-slate-50 p-6">
        {messages.length === 0 ? (
          <div className="flex h-full flex-col items-center justify-center text-center">
            <Bot
              size={48}
              className="mb-4 text-blue-600"
            />

            <h3 className="text-xl font-semibold">
              Welcome to AI Copilot
            </h3>

            <p className="mt-2 max-w-md text-sm text-muted-foreground">
              Ask questions about your inventory, warehouse
              performance, product movement, or analytics.
            </p>

            <SuggestedQuestions
                onSelect={sendUserMessage}
            />
          </div>
        ) : (
          <>
            {messages.map((message) => (
              <ChatMessage
                key={message.id}
                message={message}
              />
            ))}

            {loading && (
              <div className="flex items-center gap-3">
                <div className="flex h-10 w-10 items-center justify-center rounded-full bg-blue-600 text-white">
                  <Bot size={20} />
                </div>

                <div className="rounded-2xl border bg-white px-4 py-3 shadow-sm">
                  <p className="animate-pulse text-sm text-muted-foreground">
                    AI is thinking...
                  </p>
                </div>
              </div>
            )}

            {error && (
              <div className="rounded-lg border border-red-200 bg-red-50 p-4">
                <p className="text-sm text-red-600">
                  {error}
                </p>
              </div>
            )}
          </>
        )}

        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <ChatInput
        loading={loading}
        onSend={sendUserMessage}
      />
    </div>
  );
}