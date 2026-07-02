import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import PageHero from "../components/PageHero";
import { commerceService } from "../services/commerceService";
import { formatPrice } from "../utils/format";

export default function WishlistPage() {
  const [items, setItems] = useState([]);

  const load = async () => {
    const { data } = await commerceService.getWishlist();
    setItems(data);
  };

  useEffect(() => {
    load().catch(() => undefined);
  }, []);

  return (
    <div>
      <PageHero title="Wishlist" subtitle="Save items you love and move them to cart anytime." />
      <div className="mx-auto max-w-5xl space-y-3 px-4 py-8 sm:px-6">
        {items.map((item) => (
          <div key={item.id} className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-brand-100 bg-white p-4 shadow-soft">
            <div className="flex items-center gap-3">
              <img
                src={item.image_url || "https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=300&q=80"}
                alt={item.name}
                className="h-20 w-20 rounded-xl object-cover"
              />
              <div>
                <Link to={`/product/${item.product_id}`} className="font-display text-lg text-charcoal">
                  {item.name}
                </Link>
                <p className="text-sm text-brand-700">{formatPrice(item.price)}</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <button
                onClick={async () => {
                  await commerceService.moveWishlistToCart(item.product_id);
                  await load();
                }}
                className="rounded-full bg-charcoal px-4 py-2 text-sm font-semibold text-white hover:bg-brand-700"
              >
                Move to Cart
              </button>
              <button
                onClick={async () => {
                  await commerceService.removeWishlist(item.product_id);
                  await load();
                }}
                className="rounded-full border border-brand-200 px-4 py-2 text-sm font-semibold text-charcoal hover:bg-brand-50"
              >
                Remove
              </button>
            </div>
          </div>
        ))}
        {!items.length && <p className="rounded-2xl border border-brand-100 bg-white p-6 text-sm text-charcoal/60">No items in wishlist.</p>}
      </div>
    </div>
  );
}
