import { useEffect, useState } from "react";
import DashboardLayout from "../layouts/DashboardLayout";
import StatCard from "../components/StatCard";
import { adminService } from "../services/adminService";
import { formatPrice, titleCase } from "../utils/format";

const ORDER_STATUSES = [
  "pending",
  "confirmed",
  "packed",
  "shipped",
  "out_for_delivery",
  "delivered",
  "cancelled",
  "refunded",
];

const PAYMENT_STATUSES = ["pending", "paid", "failed", "refunded"];

export default function EmployeeDashboardPage() {
  const [analytics, setAnalytics] = useState(null);
  const [orders, setOrders] = useState([]);
  const [customers, setCustomers] = useState([]);
  const [insights, setInsights] = useState(null);
  const [filters, setFilters] = useState({ order_id: "", email: "", status_filter: "" });
  const [selectedCustomer, setSelectedCustomer] = useState(null);

  const load = async () => {
    const [analyticsRes, ordersRes, customersRes, insightsRes] = await Promise.all([
      adminService.employeeAnalytics(),
      adminService.listOrders(filters),
      adminService.listCustomers(),
      adminService.orderInsights(),
    ]);
    setAnalytics(analyticsRes.data);
    setOrders(ordersRes.data || []);
    setCustomers(customersRes.data || []);
    setInsights(insightsRes.data || null);
  };

  useEffect(() => {
    load().catch(() => undefined);
  }, []);

  return (
    <DashboardLayout
      title="Employee Dashboard"
      subtitle="Manage customers, orders, shipment flow, and operational insights (no delete privileges)."
      links={[
        { label: "Overview", to: "/employee/dashboard" },
        { label: "Shop", to: "/shop" },
        { label: "Order Tracking", to: "/order-tracking" },
      ]}
    >
      {analytics && (
        <div className="grid gap-4 md:grid-cols-3">
          <StatCard title="Assigned Orders" value={analytics.assigned_orders} />
          <StatCard title="Shipped Today" value={analytics.shipped_today} />
          <StatCard title="Pending Queries" value={analytics.pending_queries} />
        </div>
      )}

      <div className="rounded-2xl border border-brand-100 bg-white p-5 shadow-soft">
        <h2 className="font-display text-2xl text-charcoal">Order Management</h2>
        <div className="mt-3 grid gap-2 md:grid-cols-4">
          <input className="rounded-lg border border-brand-200 px-3 py-2 text-sm" placeholder="Order ID/Number" value={filters.order_id} onChange={(e) => setFilters((s) => ({ ...s, order_id: e.target.value }))} />
          <input className="rounded-lg border border-brand-200 px-3 py-2 text-sm" placeholder="Customer email" value={filters.email} onChange={(e) => setFilters((s) => ({ ...s, email: e.target.value }))} />
          <select className="rounded-lg border border-brand-200 px-3 py-2 text-sm" value={filters.status_filter} onChange={(e) => setFilters((s) => ({ ...s, status_filter: e.target.value }))}>
            <option value="">All statuses</option>
            {ORDER_STATUSES.map((status) => <option key={status} value={status}>{titleCase(status)}</option>)}
          </select>
          <button
            onClick={async () => {
              const { data } = await adminService.listOrders(filters);
              setOrders(data || []);
            }}
            className="rounded-lg bg-charcoal px-3 py-2 text-sm font-semibold text-white"
          >
            Search
          </button>
        </div>
        <div className="mt-4 space-y-2">
          {orders.map((order) => (
            <div key={order.id} className="rounded-lg border border-brand-100 p-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <p className="text-sm font-semibold text-charcoal">{order.order_number}</p>
                  <p className="text-xs text-charcoal/70">
                    {order.customer_name} ({order.customer_email}) | {formatPrice(order.total)}
                  </p>
                </div>
                <div className="flex flex-wrap gap-2">
                  <select
                    className="rounded-lg border border-brand-200 px-2 py-1 text-xs"
                    value={order.status}
                    onChange={async (e) => {
                      await adminService.updateOrder(order.id, { status: e.target.value });
                      await load();
                    }}
                  >
                    {ORDER_STATUSES.map((status) => <option key={status} value={status}>{titleCase(status)}</option>)}
                  </select>
                  <select
                    className="rounded-lg border border-brand-200 px-2 py-1 text-xs"
                    value={order.payment_status}
                    onChange={async (e) => {
                      await adminService.updateOrder(order.id, { payment_status: e.target.value });
                      await load();
                    }}
                  >
                    {PAYMENT_STATUSES.map((status) => <option key={status} value={status}>{titleCase(status)}</option>)}
                  </select>
                  <button
                    onClick={async () => {
                      const tracking = window.prompt("Tracking number");
                      if (!tracking) return;
                      const carrier = window.prompt("Carrier", "Delhivery");
                      if (!carrier) return;
                      await adminService.employeeAddShipment(order.id, carrier, tracking);
                      await load();
                    }}
                    className="rounded-lg border border-brand-200 px-3 py-1 text-xs"
                  >
                    Shipment
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="grid gap-6 xl:grid-cols-2">
        <div className="rounded-2xl border border-brand-100 bg-white p-5 shadow-soft">
          <h2 className="font-display text-2xl text-charcoal">Customer Management</h2>
          <div className="mt-3 max-h-[420px] space-y-2 overflow-y-auto pr-1">
            {customers.map((customer) => (
              <div key={customer.id} className="rounded-lg border border-brand-100 p-3">
                <p className="text-sm font-semibold text-charcoal">{customer.name}</p>
                <p className="text-xs text-charcoal/70">{customer.email}</p>
                <p className="text-xs text-brand-700">
                  Orders: {customer.total_orders} | Spend: {formatPrice(customer.total_spending)}
                </p>
                <div className="mt-2 flex flex-wrap gap-2">
                  <button
                    onClick={async () => {
                      const { data } = await adminService.customerDetail(customer.id);
                      setSelectedCustomer(data);
                    }}
                    className="rounded-full border border-brand-200 px-3 py-1 text-xs"
                  >
                    View
                  </button>
                  <button
                    onClick={async () => {
                      await adminService.blockCustomer(customer.id, !customer.is_blocked);
                      await load();
                    }}
                    className="rounded-full border border-brand-200 px-3 py-1 text-xs"
                  >
                    {customer.is_blocked ? "Unblock" : "Block"}
                  </button>
                  <button
                    onClick={async () => {
                      await adminService.resetCustomerPassword(customer.id);
                      alert("Reset link sent");
                    }}
                    className="rounded-full border border-brand-200 px-3 py-1 text-xs"
                  >
                    Reset Password
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
        <div className="rounded-2xl border border-brand-100 bg-white p-5 shadow-soft">
          <h2 className="font-display text-2xl text-charcoal">Operational Insights</h2>
          <div className="mt-3 space-y-2">
            {(insights?.status_distribution || []).map((item) => (
              <div key={item.status} className="flex items-center justify-between rounded-lg border border-brand-100 p-3">
                <p className="text-sm text-charcoal">{titleCase(item.status)}</p>
                <p className="text-sm font-semibold text-brand-700">{item.count}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {selectedCustomer && (
        <div className="rounded-2xl border border-brand-100 bg-white p-5 shadow-soft">
          <h3 className="font-display text-2xl text-charcoal">Customer Orders: {selectedCustomer.customer?.name}</h3>
          <div className="mt-3 grid gap-2 md:grid-cols-2">
            {(selectedCustomer.orders || []).map((order) => (
              <div key={order.id} className="rounded-lg border border-brand-100 p-3">
                <p className="text-sm font-semibold text-charcoal">{order.order_number}</p>
                <p className="text-xs text-charcoal/70">{titleCase(order.status)} | {titleCase(order.payment_status)}</p>
                <p className="text-xs text-brand-700">{formatPrice(order.total)}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </DashboardLayout>
  );
}
