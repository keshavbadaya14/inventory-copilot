"use client";

import { Bot, User } from "lucide-react";

import type { ChatMessage as ChatMessageType } from "@/types/copilot";

interface Props {
  message: ChatMessageType;
}

export default function ChatMessage({ message }: Props) {
  const isUser = message.role === "user";

  return (
    <div
      className={`flex items-end gap-3 ${
        isUser ? "justify-end" : "justify-start"
      }`}
    >
      {!isUser && (
        <div className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-blue-600 text-white">
          <Bot size={18} aria-hidden="true" />
        </div>
      )}

      <div
        className={`max-w-[85%] rounded-2xl px-4 py-3 shadow-sm sm:max-w-[75%] ${
          isUser
            ? "rounded-br-md bg-blue-600 text-white"
            : "rounded-bl-md border border-slate-200 bg-white text-slate-800"
        }`}
      >
        <p className="whitespace-pre-wrap break-words text-sm leading-6">
          {message.content}
        </p>
        <time
          dateTime={message.created_at}
          className={`mt-2 block text-[11px] ${
            isUser ? "text-blue-100" : "text-slate-400"
          }`}
        >
          {new Date(message.created_at).toLocaleTimeString([], {
            hour: "2-digit",
            minute: "2-digit",
          })}
        </time>
      </div>

      {isUser && (
        <div className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-slate-800 text-white">
          <User size={18} aria-hidden="true" />
        </div>
      )}
    </div>
  );
}
