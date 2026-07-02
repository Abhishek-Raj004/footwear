import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import PageHero from "../components/PageHero";
import { commerceService } from "../services/commerceService";
import { titleCase } from "../utils/format";

export default function OrderTrackingPage() {
  const [searchParams] = useSearchParams();
  const [orderNumber, setOrderNumber] = useState(searchParams.get("order") || "");
  const [result, setResult] = useState(null);

  const track = async (number) => {
    if (!number) return;
    const { data } = await commerceService.trackOrder(number);
    setResult(data);
  };

  useEffect(() => {
    if (orderNumber) {
      track(orderNumber).catch(() => undefined);
    }
  }, [orderNumber]);

  return (
    <div>
      <PageHero title="Order Tracking" subtitle="Track your shipment and order milestones in real time." />
      <div className="mx-auto max-w-3xl space-y-4 px-4 py-8 sm:px-6">
        <div className="rounded-2xl border border-brand-100 bg-white p-5 shadow-soft">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              track(orderNumber).catch(() => alert("Order not found"));
            }}
            className="flex flex-wrap gap-2"
          >
            <input
              value={orderNumber}
              onChange={(e) => setOrderNumber(e.target.value)}
              placeholder="Enter order number (e.g. ORD-20260101-123456)"
              className="min-w-[280px] flex-1 rounded-lg border border-brand-200 px-3 py-2 text-sm"
            />
            <button className="rounded-full bg-charcoal px-5 py-2 text-sm font-semibold text-white hover:bg-brand-700">Track</button>
          </form>
        </div>
        {result && (
          <div className="rounded-2xl border border-brand-100 bg-white p-5 shadow-soft">
            <h2 className="font-display text-2xl text-charcoal">{result.order_number}</h2>
            <p className="mt-2 text-sm text-charcoal/70">Order Status: {titleCase(result.status)}</p>
            <p className="text-sm text-charcoal/70">Payment: {titleCase(result.payment_status)}</p>
            <div className="mt-4 rounded-xl bg-brand-50 p-4">
              <h3 className="font-semibold text-charcoal">Shipment</h3>
              <p className="text-sm text-charcoal/70">Carrier: {result.shipment?.carrier || "Pending assignment"}</p>
              <p className="text-sm text-charcoal/70">Tracking: {result.shipment?.tracking_number || "Not available yet"}</p>
              <p className="text-sm text-charcoal/70">Status: {result.shipment?.status || "Processing"}</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
