"use client";

import { useEffect, useRef, useState } from "react";
import { useChatSession } from "@/lib/hooks/useChatSession";
import { escalateChatSession } from "@/lib/api/chat";
import { ChatBubble } from "@/components/chat/ChatBubble";
import { MiniProductCard } from "@/components/chat/MiniProductCard";
import { SuggestedActionChips } from "@/components/chat/SuggestedActionChips";

/**
 * Floating AI chat widget, mounted globally in the storefront layout
 * (docs/06-ui-ux-wireframes.md §11). Creates a session lazily on first open.
 */
export function ChatWidget() {
  const [open, setOpen] = useState(false);
  const [input, setInput] = useState("");
  const { messages, sending, escalated, ensureSession, sendMessage } = useChatSession();
  const bodyRef = useRef<HTMLDivElement>(null);
  const startedRef = useRef(false);

  useEffect(() => {
    if (open && !startedRef.current) {
      startedRef.current = true;
      ensureSession();
    }
  }, [open, ensureSession]);

  useEffect(() => {
    const el = bodyRef.current;
    if (el && typeof el.scrollTo === "function") {
      el.scrollTo({ top: el.scrollHeight });
    }
  }, [messages]);

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!input.trim() || sending) return;
    const text = input;
    setInput("");
    sendMessage(text);
  }

  async function handleEscalate() {
    const sessionId = await ensureSession();
    if (sessionId) {
      try {
        await escalateChatSession(sessionId);
      } catch {
        // Escalation endpoint may be unreachable; the visible link still communicates intent.
      }
    }
  }

  return (
    <div className="fixed bottom-4 right-4 z-50 flex flex-col items-end gap-3 sm:bottom-6 sm:right-6">
      {open && (
        <div
          className="card flex h-[70vh] w-[calc(100vw-2rem)] max-w-[380px] flex-col overflow-hidden shadow-token sm:h-[560px]"
          role="dialog"
          aria-label="StationIQ Assistant chat"
        >
          <div className="flex items-center gap-2.5 bg-[var(--accent)] px-3.5 py-3 text-[var(--accent-ink)]">
            <div className="flex h-7 w-7 items-center justify-center rounded-full bg-white/25 text-xs font-bold">
              IQ
            </div>
            <div>
              <div className="text-xs font-bold">StationIQ Assistant</div>
              <div className="text-[10.5px] opacity-85">● Online · answers from live stock</div>
            </div>
            <button
              type="button"
              className="ml-auto text-lg leading-none"
              aria-label="Close chat"
              onClick={() => setOpen(false)}
            >
              ×
            </button>
          </div>

          <div ref={bodyRef} className="flex flex-1 flex-col gap-2.5 overflow-y-auto p-3.5">
            {messages.length === 0 && !sending && (
              <p className="self-start text-xs text-[var(--ink-soft)]">
                Ask about products, stock, or your order — I&apos;ll answer from live data.
              </p>
            )}
            {messages.map((message) => (
              <div key={message.id} className="flex flex-col gap-2.5">
                <ChatBubble message={message} />
                {message.products?.map((product) => (
                  <MiniProductCard key={product.id} product={product} />
                ))}
                {message.suggestedActions && message.suggestedActions.length > 0 && (
                  <SuggestedActionChips actions={message.suggestedActions} onSelect={(a) => sendMessage(a)} />
                )}
              </div>
            ))}
            {sending && <p className="self-start text-xs text-[var(--ink-soft)]">Typing…</p>}
          </div>

          {escalated ? (
            <div className="border-t border-[var(--border)] bg-[var(--success-bg)] px-3.5 py-2.5 text-center text-[11px] font-semibold text-[var(--success)]">
              You&apos;re now connected with our support team.
            </div>
          ) : (
            <button
              type="button"
              onClick={handleEscalate}
              className="border-t border-[var(--border)] py-2 text-center text-[10.5px] text-[var(--ink-soft)] underline"
            >
              Talk to a human ↗
            </button>
          )}

          <form onSubmit={handleSubmit} className="flex items-center gap-2 border-t border-[var(--border)] px-3 py-2.5">
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder={escalated ? "A human will respond shortly…" : "Ask about products, orders, store info…"}
              className="flex-1 rounded-full border border-[var(--border)] bg-[var(--surface-2)] px-3 py-2 text-xs text-[var(--ink)] outline-none"
              aria-label="Chat message"
            />
            <button
              type="submit"
              disabled={sending || !input.trim()}
              aria-label="Send message"
              className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-[var(--accent)] text-[var(--accent-ink)] disabled:opacity-50"
            >
              ➤
            </button>
          </form>
        </div>
      )}

      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        aria-label={open ? "Close chat" : "Open chat"}
        className="flex h-12 w-12 items-center justify-center rounded-full bg-[var(--accent)] text-xl text-[var(--accent-ink)] shadow-token sm:h-14 sm:w-14"
      >
        {open ? "×" : "💬"}
      </button>
    </div>
  );
}
