import Link from "next/link";

const DEMO_ORDERS = [
  { id: "000129", date: "12 Jul 2026", status: "confirmed", total: "₹345.34" },
  { id: "000112", date: "02 Jul 2026", status: "delivered", total: "₹128.00" },
];

export default function OrderHistoryPage() {
  return (
    <div className="card overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-[var(--border)] text-left text-xs uppercase tracking-wide text-[var(--ink-soft)]">
            <th className="px-4 py-3">Order</th>
            <th className="px-4 py-3">Date</th>
            <th className="px-4 py-3">Status</th>
            <th className="px-4 py-3 text-right">Total</th>
            <th className="px-4 py-3" />
          </tr>
        </thead>
        <tbody>
          {DEMO_ORDERS.map((order) => (
            <tr key={order.id} className="border-b border-[var(--border)] last:border-0">
              <td className="px-4 py-3">SIQ-2026-{order.id}</td>
              <td className="px-4 py-3 text-[var(--ink-soft)]">{order.date}</td>
              <td className="px-4 py-3">
                <span className={`status-pill ${order.status}`}>{order.status}</span>
              </td>
              <td className="price px-4 py-3 text-right">{order.total}</td>
              <td className="px-4 py-3 text-right">
                <Link href={`/orders/${order.id}`} className="text-xs font-semibold text-[var(--accent)]">
                  View
                </Link>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
