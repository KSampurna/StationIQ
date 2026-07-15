export function SuggestedActionChips({
  actions,
  onSelect,
}: {
  actions: string[];
  onSelect: (action: string) => void;
}) {
  if (actions.length === 0) return null;
  return (
    <div className="flex flex-wrap gap-1.5 self-start" role="group" aria-label="Suggested actions">
      {actions.map((action) => (
        <button
          key={action}
          type="button"
          className="rounded-full border border-[var(--accent)] px-2.5 py-1 text-[11px] text-[var(--accent)]"
          onClick={() => onSelect(action)}
        >
          {action}
        </button>
      ))}
    </div>
  );
}
