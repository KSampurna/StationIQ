"use client";

import { useCallback, useRef, useState } from "react";
import * as chatApi from "@/lib/api/chat";
import { ApiError } from "@/lib/api/client";
import type { ChatMessage } from "@/lib/types";

let messageIdCounter = 0;
function nextId() {
  messageIdCounter += 1;
  return `msg-${messageIdCounter}`;
}

export function useChatSession() {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [sending, setSending] = useState(false);
  const [escalated, setEscalated] = useState(false);
  const [error, setError] = useState<ApiError | null>(null);
  const initializing = useRef(false);

  const ensureSession = useCallback(async () => {
    if (sessionId) return sessionId;
    if (initializing.current) return null;
    initializing.current = true;
    try {
      const session = await chatApi.createChatSession();
      setSessionId(session.id);
      return session.id;
    } catch (err) {
      const apiErr = err instanceof ApiError ? err : new ApiError({ code: "UNKNOWN", message: String(err) });
      setError(apiErr);
      return null;
    } finally {
      initializing.current = false;
    }
  }, [sessionId]);

  const sendMessage = useCallback(
    async (text: string) => {
      const trimmed = text.trim();
      if (!trimmed) return;

      setMessages((prev) => [...prev, { id: nextId(), role: "user", text: trimmed }]);
      setSending(true);
      setError(null);

      try {
        const id = sessionId ?? (await ensureSession());
        if (!id) {
          throw new ApiError({
            code: "NO_SESSION",
            message: "Couldn't start a chat session.",
          });
        }
        const res = await chatApi.sendChatMessage(id, trimmed);
        setMessages((prev) => [
          ...prev,
          {
            id: nextId(),
            role: "assistant",
            text: res.reply,
            products: res.products,
            suggestedActions: res.suggestedActions,
          },
        ]);
        setEscalated(Boolean(res.escalated));
      } catch (err) {
        const apiErr = err instanceof ApiError ? err : new ApiError({ code: "UNKNOWN", message: String(err) });
        setError(apiErr);
        setMessages((prev) => [
          ...prev,
          {
            id: nextId(),
            role: "assistant",
            text:
              apiErr.code === "NETWORK_ERROR"
                ? "I can't reach the StationIQ server right now. Please try again in a moment."
                : `Something went wrong: ${apiErr.message}`,
          },
        ]);
      } finally {
        setSending(false);
      }
    },
    [sessionId, ensureSession],
  );

  return { sessionId, messages, sending, escalated, error, ensureSession, sendMessage };
}
