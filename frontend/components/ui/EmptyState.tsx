import type { ReactNode } from "react";

export function EmptyState({
  icon = "🗂️",
  title,
  description,
  action,
}: {
  icon?: string;
  title: string;
  description?: string;
  action?: ReactNode;
}) {
  return (
    <div className="card flex flex-col items-center gap-3 px-6 py-14 text-center">
      <div className="text-3xl" aria-hidden="true">
        {icon}
      </div>
      <p className="font-display text-base">{title}</p>
      {description && <p className="max-w-sm text-sm text-[var(--ink-soft)]">{description}</p>}
      {action}
    </div>
  );
}
