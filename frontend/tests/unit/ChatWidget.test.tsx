import { afterEach, describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { ChatWidget } from "@/components/chat/ChatWidget";

function jsonResponse(body: unknown) {
  return Promise.resolve({
    ok: true,
    status: 200,
    headers: { get: (key: string) => (key.toLowerCase() === "content-type" ? "application/json" : null) },
    json: async () => body,
  } as Response);
}

const MESSAGE_REPLY = {
  reply: "Yes! I found 3 A4 notebooks under ₹100. Here are the top matches:",
  intent: "PRODUCT_SEARCH",
  products: [
    { id: "p1", name: "Camlin A4 Notebook 200pg", effectivePrice: 85.5, availabilityStatus: "in_stock" as const },
  ],
  suggestedActions: ["View all notebooks", "Filter by brand"],
  escalated: false,
};

describe("ChatWidget", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("renders suggested-action chips and re-sends the chip text as a message on click", async () => {
    const fetchMock = vi.fn().mockImplementation((url: string) => {
      if (typeof url === "string" && url.includes("/chat/sessions") && !url.includes("/messages")) {
        return jsonResponse({ id: "session-1" });
      }
      return jsonResponse(MESSAGE_REPLY);
    });
    vi.stubGlobal("fetch", fetchMock);

    const user = userEvent.setup();
    render(<ChatWidget />);

    await user.click(screen.getByRole("button", { name: /open chat/i }));

    const input = await screen.findByLabelText(/chat message/i);
    await user.type(input, "Do you have A4 notebooks under 100?");
    await user.click(screen.getByRole("button", { name: /send message/i }));

    const chip = await screen.findByRole("button", { name: "View all notebooks" });
    expect(screen.getByRole("button", { name: "Filter by brand" })).toBeInTheDocument();

    fetchMock.mockClear();
    await user.click(chip);

    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/chat/sessions/session-1/messages"),
      expect.objectContaining({
        method: "POST",
        body: JSON.stringify({ text: "View all notebooks" }),
      }),
    );
    expect(await screen.findAllByText("View all notebooks")).not.toHaveLength(0);
  });
});
