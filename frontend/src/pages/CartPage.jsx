import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import PageHero from "../components/PageHero";
import { commerceService } from "../services/commerceService";
import { formatPrice } from "../utils/format";

export default function CartPage() {
  const [cart, setCart] = useState({ items: [], subtotal: 0, tax: 0, discount: 0, total: 0 });
  const [coupon, setCoupon] = useState("");

  const load = async () => {
    const { data } = await commerceService.getCart(coupon || undefined);
    setCart(data);
  };

  useEffect(() => {
    load().catch(() => undefined);
  }, []);

  return (
    <div>
      <PageHero title="Cart" subtitle="Review your items, apply coupon codes, and proceed to checkout." />
      <div className="mx-auto grid max-w-7xl gap-6 px-4 py-8 lg:grid-cols-[1fr_360px] sm:px-6">
        <div className="space-y-3">
          {cart.items.map((item) => (
            <div key={item.id} className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-brand-100 bg-white p-4 shadow-soft">
              <div>
                <h3 className="font-display text-lg text-charcoal">{item.product_name}</h3>
                <p className="text-sm text-charcoal/60">
                  {item.selected_size ? `Size: ${item.selected_size}` : "Standard fit"} |{" "}
                  {item.selected_color ? `Color: ${item.selected_color}` : "Default color"}
                </p>
                <p className="text-sm text-brand-700">{formatPrice(item.unit_price)}</p>
              </div>
              <div className="flex items-center gap-2">
                <input
                  type="number"
                  min={1}
                  max={20}
                  value={item.quantity}
                  onChange={async (e) => {
                    await commerceService.updateCartItem(item.id, Number(e.target.value || 1));
                    await load();
                  }}
                  className="w-20 rounded-lg border border-brand-200 px-3 py-2"
                />
                <button
                  onClick={async () => {
                    await commerceService.removeCartItem(item.id);
                    await load();
                  }}
                  className="rounded-full border border-brand-200 px-3 py-2 text-sm font-semibold text-charcoal"
                >
                  Remove
                </button>
              </div>
            </div>
          ))}
          {!cart.items.length && <p className="rounded-2xl border border-brand-100 bg-white p-6 text-sm text-charcoal/60">Your cart is empty.</p>}
        </div>

        <aside className="h-fit rounded-2xl border border-brand-100 bg-white p-5 shadow-soft">
          <h3 className="font-display text-xl text-charcoal">Cart Summary</h3>
          <div className="mt-4 space-y-2 text-sm text-charcoal/75">
            <p className="flex justify-between">
              <span>Subtotal</span>
              <span>{formatPrice(cart.subtotal)}</span>
            </p>
            <p className="flex justify-between">
              <span>Tax</span>
              <span>{formatPrice(cart.tax)}</span>
            </p>
            <p className="flex justify-between">
              <span>Discount</span>
              <span>-{formatPrice(cart.discount)}</span>
            </p>
            <p className="flex justify-between border-t border-brand-100 pt-2 font-semibold text-charcoal">
              <span>Total</span>
              <span>{formatPrice(cart.total)}</span>
            </p>
          </div>
          <div className="mt-4 space-y-2">
            <input
              value={coupon}
              onChange={(e) => setCoupon(e.target.value)}
              placeholder="Coupon code"
              className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm"
            />
            <button onClick={() => load()} className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm font-semibold text-charcoal hover:bg-brand-50">
              Apply Coupon
            </button>
          </div>
          <Link
            to="/checkout"
            className="mt-4 block rounded-full bg-charcoal px-4 py-3 text-center text-sm font-semibold text-white hover:bg-brand-700"
          >
            Proceed to Checkout
          </Link>
        </aside>
      </div>
    </div>
  );
}
