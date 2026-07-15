import type { ChatMessage } from "@/lib/types";

export function ChatBubble({ message }: { message: ChatMessage }) {
  const isUser = message.role === "user";
  return (
    <div
      className={`max-w-[80%] rounded-xl px-3 py-2 text-xs leading-relaxed ${
        isUser
          ? "self-end rounded-br-sm bg-[var(--accent)] text-[var(--accent-ink)]"
          : "self-start rounded-bl-sm border border-[var(--border)] bg-[var(--surface-2)] text-[var(--ink)]"
      }`}
    >
      {message.text}
    </div>
  );
}
