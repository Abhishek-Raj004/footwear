export default function StatCard({ title, value, subtitle }) {
  return (
    <div className="rounded-2xl border border-brand-100 bg-white p-5 shadow-soft">
      <p className="text-xs uppercase tracking-wide text-charcoal/50">{title}</p>
      <p className="mt-2 font-display text-3xl text-charcoal">{value}</p>
      {subtitle && <p className="mt-1 text-sm text-charcoal/60">{subtitle}</p>}
    </div>
  );
}
