export function SpecTable({ specifications }: { specifications: Record<string, string | number | boolean> }) {
  const entries = Object.entries(specifications);
  if (entries.length === 0) return null;

  return (
    <table className="w-full text-sm">
      <tbody>
        {entries.map(([key, value]) => (
          <tr key={key} className="border-b border-[var(--border)] last:border-0">
            <td className="py-2 pr-4 capitalize text-[var(--ink-soft)]">{key}</td>
            <td className="py-2 font-medium">{String(value)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
