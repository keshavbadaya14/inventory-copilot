"use client";

import { useState } from "react";
import {
  Bot,
  Check,
  ChevronLeft,
  ChevronRight,
  Pencil,
  User,
  X,
} from "lucide-react";

import type { ChatMessage as ChatMessageType } from "@/types/copilot";

interface Props {
  message: ChatMessageType;
  disabled?: boolean;
  onEditPrompt?: (turnId: number, content: string) => void;
  onSelectVersion?: (turnId: number, versionNumber: number) => void;
}

export default function ChatMessage({
  message,
  disabled = false,
  onEditPrompt,
  onSelectVersion,
}: Props) {
  const isUser = message.role === "user";
  const turnId = message.turn_id;
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState(message.content);

  function saveEdit() {
    const text = draft.trim();
    if (!text || message.turn_id == null) return;
    onEditPrompt?.(message.turn_id, text);
    setEditing(false);
  }

  return (
    <div
      className={`group flex items-end gap-3 ${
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
        {editing ? (
          <div className="w-64 max-w-[60vw] space-y-2">
            <textarea
              value={draft}
              onChange={(event) => setDraft(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === "Escape") setEditing(false);
                if (event.key === "Enter" && !event.shiftKey) {
                  event.preventDefault();
                  saveEdit();
                }
              }}
              aria-label="Edit your prompt"
              autoFocus
              className="max-h-48 min-h-20 w-full resize-y rounded-lg border border-blue-300 bg-blue-700/40 p-2 text-sm text-white outline-none focus:ring-2 focus:ring-blue-200"
            />
            <div className="flex justify-end gap-2">
              <button
                type="button"
                onClick={() => {
                  setDraft(message.content);
                  setEditing(false);
                }}
                disabled={disabled}
                className="inline-flex items-center gap-1 rounded-md px-2 py-1 text-xs text-blue-100 hover:bg-blue-500 disabled:opacity-50"
              >
                <X size={13} aria-hidden="true" />
                Cancel
              </button>
              <button
                type="button"
                onClick={saveEdit}
                disabled={disabled || !draft.trim()}
                className="inline-flex items-center gap-1 rounded-md bg-white px-2 py-1 text-xs font-medium text-blue-700 hover:bg-blue-50 disabled:opacity-50"
              >
                <Check size={13} aria-hidden="true" />
                Run
              </button>
            </div>
          </div>
        ) : (
          <p className="whitespace-pre-wrap break-words text-sm leading-6">
            {message.content}
          </p>
        )}

        {isUser && message.version_count > 1 && turnId != null && (
          <div className="mt-2 flex items-center justify-end gap-1 text-[11px] text-blue-100">
            <button
              type="button"
              onClick={() =>
                onSelectVersion?.(turnId, message.version - 1)
              }
              disabled={disabled || message.version <= 1}
              aria-label="Show previous prompt version"
              className="rounded p-0.5 hover:bg-blue-500 disabled:cursor-not-allowed disabled:opacity-40"
            >
              <ChevronLeft size={14} aria-hidden="true" />
            </button>
            <span>
              {message.version}/{message.version_count}
            </span>
            <button
              type="button"
              onClick={() =>
                onSelectVersion?.(turnId, message.version + 1)
              }
              disabled={
                disabled || message.version >= message.version_count
              }
              aria-label="Show next prompt version"
              className="rounded p-0.5 hover:bg-blue-500 disabled:cursor-not-allowed disabled:opacity-40"
            >
              <ChevronRight size={14} aria-hidden="true" />
            </button>
          </div>
        )}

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

      {isUser && onEditPrompt && !editing && (
        <button
          type="button"
          onClick={() => {
            setDraft(message.content);
            setEditing(true);
          }}
          disabled={disabled || turnId == null}
          aria-label="Edit prompt"
          title="Edit prompt"
          className="rounded-md p-1.5 text-slate-400 opacity-0 transition hover:bg-slate-200 hover:text-slate-700 group-hover:opacity-100 focus:opacity-100 disabled:cursor-not-allowed disabled:opacity-30"
        >
          <Pencil size={14} aria-hidden="true" />
        </button>
      )}

      {isUser && (
        <div className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-slate-800 text-white">
          <User size={18} aria-hidden="true" />
        </div>
      )}
    </div>
  );
}
