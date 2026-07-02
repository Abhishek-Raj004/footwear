import { useEffect, useState } from "react";
import DashboardLayout from "../layouts/DashboardLayout";
import { commerceService } from "../services/commerceService";
import { formatPrice, titleCase } from "../utils/format";

export default function UserDashboardPage() {
  const [orders, setOrders] = useState([]);

  useEffect(() => {
    commerceService
      .listOrders()
      .then((res) => setOrders(res.data || []))
      .catch(() => undefined);
  }, []);

  return (
    <DashboardLayout
      title="Customer Dashboard"
      subtitle="Manage your profile, orders, and activity."
      links={[
        { label: "Dashboard", to: "/dashboard" },
        { label: "Wishlist", to: "/wishlist" },
        { label: "Cart", to: "/cart" },
        { label: "Track Order", to: "/order-tracking" },
      ]}
    >
      <div className="rounded-2xl border border-brand-100 bg-white p-5 shadow-soft">
        <h2 className="font-display text-2xl text-charcoal">Recent Orders</h2>
        <div className="mt-4 space-y-3">
          {orders.map((order) => (
            <div key={order.id} className="rounded-xl border border-brand-100 p-4">
              <p className="text-sm font-semibold text-charcoal">{order.order_number}</p>
              <p className="text-sm text-charcoal/70">
                {titleCase(order.status)} | Payment: {titleCase(order.payment_status)}
              </p>
              <p className="text-sm text-brand-700">{formatPrice(order.total)}</p>
            </div>
          ))}
          {!orders.length && <p className="text-sm text-charcoal/60">No orders yet.</p>}
        </div>
      </div>
    </DashboardLayout>
  );
}
