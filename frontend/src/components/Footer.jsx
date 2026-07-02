export default function Footer() {
  return (
    <footer className="mt-16 border-t border-brand-100 bg-charcoal text-white">
      <div className="mx-auto grid max-w-7xl gap-8 px-4 py-10 sm:grid-cols-2 sm:px-6 lg:grid-cols-4">
        <div>
          <h3 className="font-display text-xl">TerraSole</h3>
          <p className="mt-3 text-sm text-white/70">Premium footwear for every terrain and every day.</p>
        </div>
        <div>
          <h4 className="text-sm font-semibold uppercase tracking-wide text-brand-200">Shop</h4>
          <ul className="mt-3 space-y-2 text-sm text-white/70">
            <li>Sneakers</li>
            <li>Running</li>
            <li>Formal</li>
            <li>Sandals</li>
          </ul>
        </div>
        <div>
          <h4 className="text-sm font-semibold uppercase tracking-wide text-brand-200">Support</h4>
          <ul className="mt-3 space-y-2 text-sm text-white/70">
            <li>Order Tracking</li>
            <li>Returns</li>
            <li>Help Center</li>
            <li>Shipping Info</li>
          </ul>
        </div>
        <div>
          <h4 className="text-sm font-semibold uppercase tracking-wide text-brand-200">Visit Us</h4>
          <p className="mt-3 text-sm text-white/70">
            MG Road, Bengaluru
            <br />
            India - 560001
          </p>
        </div>
      </div>
      <div className="border-t border-white/10 py-4 text-center text-xs text-white/60">
        Copyright {new Date().getFullYear()} TerraSole Footwear Store. All rights reserved.
      </div>
    </footer>
  );
}
