import PageHero from "../components/PageHero";

export default function AboutPage() {
  return (
    <div>
      <PageHero title="About TerraSole" subtitle="A footwear brand blending comfort engineering with contemporary style." />
      <div className="mx-auto grid max-w-7xl gap-8 px-4 py-10 lg:grid-cols-2 sm:px-6">
        <img
          src="https://images.unsplash.com/photo-1549298916-b41d501d3772?auto=format&fit=crop&w=1200&q=80"
          alt="About footwear store"
          className="h-[420px] w-full rounded-3xl object-cover shadow-soft"
        />
        <div className="space-y-4 text-sm leading-relaxed text-charcoal/75">
          <p>
            TerraSole started with a simple mission: create shoes that look sharp, feel great, and support active lives.
            From performance runners to office-ready formal footwear, every pair is selected for durability and comfort.
          </p>
          <p>
            We combine in-store craftsmanship with digital convenience, offering reliable delivery, transparent tracking,
            secure payments, and responsive support through our customer-first commerce platform.
          </p>
          <p>
            Our retail and fulfillment teams work side-by-side to keep stock fresh, quality high, and service fast.
            Whether you shop online or pick up in-store, we make sure each order is handled with care.
          </p>
        </div>
      </div>
    </div>
  );
}
