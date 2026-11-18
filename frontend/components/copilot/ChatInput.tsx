"use client";

import { useState } from "react";

import { SendHorizontal } from "lucide-react";

import TextareaAutosize from "react-textarea-autosize";

interface Props {
  loading: boolean;
  onSend: (message: string) => void;
}

export default function ChatInput({
  loading,
  onSend,
}: Props) {
  const [message, setMessage] = useState("");

  function handleSend() {
    const text = message.trim();

    if (!text || loading) return;

    onSend(text);

    setMessage("");
  }

  function handleKeyDown(
    e: React.KeyboardEvent<HTMLTextAreaElement>
  ) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  }

  return (
    <div className="border-t bg-white p-4">
      <div className="flex items-end gap-3 rounded-xl border p-3">
        <TextareaAutosize
            minRows={1}
            maxRows={6}
            value={message}
            disabled={loading}
            aria-label="Message the inventory assistant"
            placeholder="Ask about your inventory..."
            onChange={(e) => setMessage(e.target.value)}
            onKeyDown={handleKeyDown}
            className="flex-1 resize-none bg-transparent outline-none"
        />

        <button
          onClick={handleSend}
          disabled={loading || !message.trim()}
          className="rounded-lg bg-blue-600 p-3 text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
        >
          <SendHorizontal size={18} />
        </button>
      </div>

      <p className="mt-2 text-xs text-muted-foreground">
        Press <span className="font-medium">Enter</span> to send •{" "}
        <span className="font-medium">Shift + Enter</span> for a new line
      </p>
    </div>
  );
}