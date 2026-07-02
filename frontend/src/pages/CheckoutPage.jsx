import { useState } from "react";
import { useNavigate } from "react-router-dom";
import PageHero from "../components/PageHero";
import { commerceService } from "../services/commerceService";

export default function CheckoutPage() {
  const navigate = useNavigate();
  const [form, setForm] = useState({
    line1: "",
    line2: "",
    city: "",
    state: "",
    country: "India",
    postal_code: "",
  });
  const [deliveryType, setDeliveryType] = useState("home_delivery");
  const [paymentProvider, setPaymentProvider] = useState("cod");
  const [couponCode, setCouponCode] = useState("");

  const onSubmit = async (e) => {
    e.preventDefault();
    try {
      const { data } = await commerceService.checkout({
        shipping_address: { ...form, label: "shipping" },
        billing_address: { ...form, label: "billing" },
        delivery_type: deliveryType,
        coupon_code: couponCode || undefined,
        payment_provider: paymentProvider,
      });
      if (paymentProvider !== "cod") {
        await commerceService.createPaymentIntent(data.id, paymentProvider);
      }
      alert(`Order placed: ${data.order_number}`);
      navigate(`/order-tracking?order=${data.order_number}`);
    } catch (err) {
      alert(err.response?.data?.detail || "Checkout failed");
    }
  };

  return (
    <div>
      <PageHero title="Checkout" subtitle="Secure checkout with shipping, billing, delivery type, and payment options." />
      <form onSubmit={onSubmit} className="mx-auto my-8 max-w-3xl space-y-4 rounded-2xl border border-brand-100 bg-white p-6 shadow-soft">
        <h2 className="font-display text-2xl text-charcoal">Shipping & Billing Address</h2>
        <input className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm" placeholder="Address line 1" value={form.line1} onChange={(e) => setForm((s) => ({ ...s, line1: e.target.value }))} required />
        <input className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm" placeholder="Address line 2" value={form.line2} onChange={(e) => setForm((s) => ({ ...s, line2: e.target.value }))} />
        <div className="grid gap-3 sm:grid-cols-3">
          <input className="rounded-lg border border-brand-200 px-3 py-2 text-sm" placeholder="City" value={form.city} onChange={(e) => setForm((s) => ({ ...s, city: e.target.value }))} required />
          <input className="rounded-lg border border-brand-200 px-3 py-2 text-sm" placeholder="State" value={form.state} onChange={(e) => setForm((s) => ({ ...s, state: e.target.value }))} required />
          <input className="rounded-lg border border-brand-200 px-3 py-2 text-sm" placeholder="Postal code" value={form.postal_code} onChange={(e) => setForm((s) => ({ ...s, postal_code: e.target.value }))} required />
        </div>

        <div className="grid gap-3 sm:grid-cols-2">
          <select className="rounded-lg border border-brand-200 px-3 py-2 text-sm" value={deliveryType} onChange={(e) => setDeliveryType(e.target.value)}>
            <option value="home_delivery">Home Delivery</option>
            <option value="store_pickup">Store Pickup</option>
          </select>
          <select className="rounded-lg border border-brand-200 px-3 py-2 text-sm" value={paymentProvider} onChange={(e) => setPaymentProvider(e.target.value)}>
            <option value="cod">Cash on Delivery</option>
            <option value="stripe">Stripe</option>
            <option value="razorpay">Razorpay</option>
          </select>
        </div>
        <input className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm" placeholder="Coupon code (optional)" value={couponCode} onChange={(e) => setCouponCode(e.target.value)} />
        <button type="submit" className="w-full rounded-full bg-charcoal px-4 py-3 text-sm font-semibold text-white hover:bg-brand-700">
          Place Order
        </button>
      </form>
    </div>
  );
}
