import { Link } from "react-router-dom";

export default function DashboardLayout({ title, subtitle, links = [], children }) {
  return (
    <div className="mx-auto mt-8 grid max-w-7xl gap-6 px-4 sm:grid-cols-[240px_1fr] sm:px-6">
      <aside className="rounded-2xl border border-brand-100 bg-white p-4 shadow-soft">
        <h2 className="font-display text-xl text-charcoal">{title}</h2>
        <p className="mt-1 text-sm text-charcoal/60">{subtitle}</p>
        <div className="mt-4 space-y-2">
          {links.map((item) => (
            <Link
              key={item.to}
              to={item.to}
              className="block rounded-lg border border-brand-100 px-3 py-2 text-sm text-charcoal transition hover:bg-brand-50"
            >
              {item.label}
            </Link>
          ))}
        </div>
      </aside>
      <section className="space-y-6">{children}</section>
    </div>
  );
}
