export default function PageHero({ title, subtitle }) {
  return (
    <div className="bg-hero-texture border-b border-brand-100">
      <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6">
        <h1 className="font-display text-4xl text-charcoal">{title}</h1>
        <p className="mt-2 max-w-2xl text-sm text-charcoal/70">{subtitle}</p>
      </div>
    </div>
  );
}
