import { apiFetch } from "@/lib/api/client";
import type { ChatMessageResponse, ChatSession } from "@/lib/types";

export function createChatSession(): Promise<ChatSession> {
  return apiFetch<ChatSession>("/chat/sessions", {
    method: "POST",
    withGuestCart: true,
  });
}

export function sendChatMessage(
  sessionId: string,
  text: string,
): Promise<ChatMessageResponse> {
  return apiFetch<ChatMessageResponse>(`/chat/sessions/${sessionId}/messages`, {
    method: "POST",
    withGuestCart: true,
    body: JSON.stringify({ text }),
  });
}

export function escalateChatSession(sessionId: string): Promise<{ escalated: boolean }> {
  return apiFetch<{ escalated: boolean }>(`/chat/sessions/${sessionId}/escalate`, {
    method: "POST",
    withGuestCart: true,
  });
}
