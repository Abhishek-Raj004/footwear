import { useEffect, useMemo, useState } from "react";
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

export default function AdminDashboardPage() {
  const [tab, setTab] = useState("overview");
  const [analytics, setAnalytics] = useState(null);
  const [insights, setInsights] = useState(null);
  const [employees, setEmployees] = useState([]);
  const [customers, setCustomers] = useState([]);
  const [orders, setOrders] = useState([]);
  const [inventory, setInventory] = useState([]);
  const [selectedCustomer, setSelectedCustomer] = useState(null);

  const [employeeForm, setEmployeeForm] = useState({ name: "", email: "", phone: "" });
  const [customerForm, setCustomerForm] = useState({ name: "", email: "", password: "", phone: "" });
  const [orderFilters, setOrderFilters] = useState({ order_id: "", email: "", status_filter: "" });
  const [inventorySearch, setInventorySearch] = useState("");

  const [manualOrder, setManualOrder] = useState({
    customer_id: "",
    assigned_employee_id: "",
    status: "pending",
    payment_status: "pending",
    delivery_type: "home_delivery",
    payment_provider: "cod",
    coupon_code: "",
    product_id: "",
    quantity: 1,
  });

  const loadAll = async () => {
    const [analyticsRes, insightsRes, employeesRes, customersRes, ordersRes, inventoryRes] = await Promise.all([
      adminService.analytics(),
      adminService.orderInsights(),
      adminService.listEmployees(),
      adminService.listCustomers(),
      adminService.listOrders(orderFilters),
      adminService.inventoryOverview(inventorySearch),
    ]);
    setAnalytics(analyticsRes.data);
    setInsights(insightsRes.data);
    setEmployees(employeesRes.data || []);
    setCustomers(customersRes.data || []);
    setOrders(ordersRes.data || []);
    setInventory(inventoryRes.data || []);
  };

  useEffect(() => {
    loadAll().catch(() => undefined);
  }, []);

  const customerMap = useMemo(() => {
    const map = new Map();
    customers.forEach((customer) => map.set(customer.id, customer));
    return map;
  }, [customers]);

  return (
    <DashboardLayout
      title="Admin Dashboard"
      subtitle="Full access to employees, customers, orders, inventory, offers, and insights."
      links={[
        { label: "Overview", to: "/admin/dashboard" },
        { label: "Shop", to: "/shop" },
        { label: "Blog", to: "/blog" },
      ]}
    >
      {analytics && (
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          <StatCard title="Revenue" value={formatPrice(analytics.total_revenue)} />
          <StatCard title="Orders" value={analytics.total_orders} />
          <StatCard title="Pending Orders" value={analytics.pending_orders} />
          <StatCard title="Low Stock" value={analytics.low_stock_products} />
        </div>
      )}

      <div className="flex flex-wrap gap-2">
        {["overview", "employees", "customers", "orders", "inventory", "offers"].map((value) => (
          <button
            key={value}
            onClick={() => setTab(value)}
            className={`rounded-full px-4 py-2 text-xs font-semibold uppercase tracking-wide ${
              tab === value ? "bg-charcoal text-white" : "border border-brand-200 bg-white text-charcoal"
            }`}
          >
            {value}
          </button>
        ))}
      </div>

      {tab === "overview" && (
        <div className="grid gap-6 xl:grid-cols-2">
          <div className="rounded-2xl border border-brand-100 bg-white p-5 shadow-soft">
            <h2 className="font-display text-2xl text-charcoal">Top Customers</h2>
            <div className="mt-3 space-y-2">
              {(insights?.top_customers || []).slice(0, 8).map((item) => (
                <div key={item.customer_id} className="rounded-lg border border-brand-100 p-3">
                  <p className="text-sm font-semibold text-charcoal">{item.name}</p>
                  <p className="text-xs text-charcoal/70">{item.email}</p>
                  <p className="text-xs text-brand-700">
                    Orders: {item.orders} | Spend: {formatPrice(item.spend)}
                  </p>
                </div>
              ))}
            </div>
          </div>
          <div className="rounded-2xl border border-brand-100 bg-white p-5 shadow-soft">
            <h2 className="font-display text-2xl text-charcoal">Recent Order Mapping</h2>
            <div className="mt-3 space-y-2">
              {(insights?.recent_orders || []).slice(0, 8).map((order) => (
                <div key={order.id} className="rounded-lg border border-brand-100 p-3">
                  <p className="text-sm font-semibold text-charcoal">{order.order_number}</p>
                  <p className="text-xs text-charcoal/70">
                    {order.customer_name} | {order.customer_email}
                  </p>
                  <p className="text-xs text-brand-700">
                    {titleCase(order.status)} | {formatPrice(order.total)}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {tab === "employees" && (
        <div className="grid gap-6 xl:grid-cols-2">
          <div className="rounded-2xl border border-brand-100 bg-white p-5 shadow-soft">
            <h2 className="font-display text-2xl text-charcoal">Create Employee</h2>
            <form
              onSubmit={async (e) => {
                e.preventDefault();
                await adminService.createEmployee(employeeForm);
                setEmployeeForm({ name: "", email: "", phone: "" });
                await loadAll();
              }}
              className="mt-3 space-y-2"
            >
              <input
                className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm"
                placeholder="Name"
                value={employeeForm.name}
                onChange={(e) => setEmployeeForm((s) => ({ ...s, name: e.target.value }))}
                required
              />
              <input
                className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm"
                placeholder="Email"
                type="email"
                value={employeeForm.email}
                onChange={(e) => setEmployeeForm((s) => ({ ...s, email: e.target.value }))}
                required
              />
              <input
                className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm"
                placeholder="Phone"
                value={employeeForm.phone}
                onChange={(e) => setEmployeeForm((s) => ({ ...s, phone: e.target.value }))}
              />
              <button className="w-full rounded-full bg-charcoal px-4 py-3 text-sm font-semibold text-white hover:bg-brand-700">
                Create Employee
              </button>
            </form>
          </div>
          <div className="rounded-2xl border border-brand-100 bg-white p-5 shadow-soft">
            <h2 className="font-display text-2xl text-charcoal">Manage Employees</h2>
            <div className="mt-3 space-y-2">
              {employees.map((employee) => (
                <div key={employee.id} className="rounded-lg border border-brand-100 p-3">
                  <p className="text-sm font-semibold text-charcoal">{employee.name}</p>
                  <p className="text-xs text-charcoal/70">{employee.email}</p>
                  <div className="mt-2 flex flex-wrap gap-2">
                    <button
                      onClick={async () => {
                        await adminService.updateEmployee(employee.id, { is_active: !employee.is_active });
                        await loadAll();
                      }}
                      className="rounded-full border border-brand-200 px-3 py-1 text-xs"
                    >
                      {employee.is_active ? "Deactivate" : "Activate"}
                    </button>
                    <button
                      onClick={async () => {
                        await adminService.updateEmployee(employee.id, { is_blocked: !employee.is_blocked });
                        await loadAll();
                      }}
                      className="rounded-full border border-brand-200 px-3 py-1 text-xs"
                    >
                      {employee.is_blocked ? "Unblock" : "Block"}
                    </button>
                    <button
                      onClick={async () => {
                        await adminService.resetEmployeePassword(employee.id);
                        alert("Reset link sent");
                      }}
                      className="rounded-full border border-brand-200 px-3 py-1 text-xs"
                    >
                      Reset Password
                    </button>
                    <button
                      onClick={async () => {
                        if (!window.confirm("Delete employee?")) return;
                        await adminService.deleteEmployee(employee.id);
                        await loadAll();
                      }}
                      className="rounded-full border border-red-300 px-3 py-1 text-xs text-red-600"
                    >
                      Delete
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {tab === "customers" && (
        <div className="grid gap-6 xl:grid-cols-2">
          <div className="rounded-2xl border border-brand-100 bg-white p-5 shadow-soft">
            <h2 className="font-display text-2xl text-charcoal">Create Customer</h2>
            <form
              onSubmit={async (e) => {
                e.preventDefault();
                await adminService.createCustomer(customerForm);
                setCustomerForm({ name: "", email: "", password: "", phone: "" });
                await loadAll();
              }}
              className="mt-3 space-y-2"
            >
              <input className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm" placeholder="Name" value={customerForm.name} onChange={(e) => setCustomerForm((s) => ({ ...s, name: e.target.value }))} required />
              <input className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm" placeholder="Email" type="email" value={customerForm.email} onChange={(e) => setCustomerForm((s) => ({ ...s, email: e.target.value }))} required />
              <input className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm" placeholder="Phone" value={customerForm.phone} onChange={(e) => setCustomerForm((s) => ({ ...s, phone: e.target.value }))} />
              <input className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm" placeholder="Password" type="password" value={customerForm.password} onChange={(e) => setCustomerForm((s) => ({ ...s, password: e.target.value }))} required />
              <button className="w-full rounded-full bg-charcoal px-4 py-3 text-sm font-semibold text-white hover:bg-brand-700">Create Customer</button>
            </form>
          </div>
          <div className="rounded-2xl border border-brand-100 bg-white p-5 shadow-soft">
            <h2 className="font-display text-2xl text-charcoal">Manage Customers</h2>
            <div className="mt-3 max-h-[560px] space-y-2 overflow-y-auto pr-1">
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
                      View Orders
                    </button>
                    <button
                      onClick={async () => {
                        await adminService.blockCustomer(customer.id, !customer.is_blocked);
                        await loadAll();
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
                    <button
                      onClick={async () => {
                        if (!window.confirm("Archive customer?")) return;
                        await adminService.deleteCustomer(customer.id);
                        await loadAll();
                      }}
                      className="rounded-full border border-red-300 px-3 py-1 text-xs text-red-600"
                    >
                      Archive
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
          {selectedCustomer && (
            <div className="xl:col-span-2 rounded-2xl border border-brand-100 bg-white p-5 shadow-soft">
              <h3 className="font-display text-2xl text-charcoal">Order History: {selectedCustomer.customer?.name}</h3>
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
        </div>
      )}

      {tab === "orders" && (
        <div className="space-y-6">
          <div className="rounded-2xl border border-brand-100 bg-white p-5 shadow-soft">
            <h2 className="font-display text-2xl text-charcoal">Create Manual Order</h2>
            <form
              onSubmit={async (e) => {
                e.preventDefault();
                await adminService.createOrder({
                  customer_id: Number(manualOrder.customer_id),
                  assigned_employee_id: manualOrder.assigned_employee_id ? Number(manualOrder.assigned_employee_id) : null,
                  status: manualOrder.status,
                  payment_status: manualOrder.payment_status,
                  delivery_type: manualOrder.delivery_type,
                  payment_provider: manualOrder.payment_provider,
                  coupon_code: manualOrder.coupon_code || null,
                  items: [{ product_id: Number(manualOrder.product_id), quantity: Number(manualOrder.quantity), size: null, color: null }],
                });
                setManualOrder({
                  customer_id: "",
                  assigned_employee_id: "",
                  status: "pending",
                  payment_status: "pending",
                  delivery_type: "home_delivery",
                  payment_provider: "cod",
                  coupon_code: "",
                  product_id: "",
                  quantity: 1,
                });
                await loadAll();
              }}
              className="mt-3 grid gap-2 md:grid-cols-4"
            >
              <select className="rounded-lg border border-brand-200 px-3 py-2 text-sm" value={manualOrder.customer_id} onChange={(e) => setManualOrder((s) => ({ ...s, customer_id: e.target.value }))} required>
                <option value="">Customer</option>
                {customers.map((customer) => <option key={customer.id} value={customer.id}>{customer.name}</option>)}
              </select>
              <select className="rounded-lg border border-brand-200 px-3 py-2 text-sm" value={manualOrder.product_id} onChange={(e) => setManualOrder((s) => ({ ...s, product_id: e.target.value }))} required>
                <option value="">Product</option>
                {inventory.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}
              </select>
              <input type="number" min={1} className="rounded-lg border border-brand-200 px-3 py-2 text-sm" value={manualOrder.quantity} onChange={(e) => setManualOrder((s) => ({ ...s, quantity: Number(e.target.value || 1) }))} />
              <select className="rounded-lg border border-brand-200 px-3 py-2 text-sm" value={manualOrder.assigned_employee_id} onChange={(e) => setManualOrder((s) => ({ ...s, assigned_employee_id: e.target.value }))}>
                <option value="">Assign Employee</option>
                {employees.map((employee) => <option key={employee.id} value={employee.id}>{employee.name}</option>)}
              </select>
              <select className="rounded-lg border border-brand-200 px-3 py-2 text-sm" value={manualOrder.status} onChange={(e) => setManualOrder((s) => ({ ...s, status: e.target.value }))}>
                {ORDER_STATUSES.map((status) => <option key={status} value={status}>{titleCase(status)}</option>)}
              </select>
              <select className="rounded-lg border border-brand-200 px-3 py-2 text-sm" value={manualOrder.payment_status} onChange={(e) => setManualOrder((s) => ({ ...s, payment_status: e.target.value }))}>
                {PAYMENT_STATUSES.map((status) => <option key={status} value={status}>{titleCase(status)}</option>)}
              </select>
              <input className="rounded-lg border border-brand-200 px-3 py-2 text-sm" placeholder="Coupon code" value={manualOrder.coupon_code} onChange={(e) => setManualOrder((s) => ({ ...s, coupon_code: e.target.value }))} />
              <button className="rounded-lg bg-charcoal px-3 py-2 text-sm font-semibold text-white">Create Order</button>
            </form>
          </div>

          <div className="rounded-2xl border border-brand-100 bg-white p-5 shadow-soft">
            <div className="grid gap-2 md:grid-cols-4">
              <input className="rounded-lg border border-brand-200 px-3 py-2 text-sm" placeholder="Order ID / Number" value={orderFilters.order_id} onChange={(e) => setOrderFilters((s) => ({ ...s, order_id: e.target.value }))} />
              <input className="rounded-lg border border-brand-200 px-3 py-2 text-sm" placeholder="Customer Email" value={orderFilters.email} onChange={(e) => setOrderFilters((s) => ({ ...s, email: e.target.value }))} />
              <select className="rounded-lg border border-brand-200 px-3 py-2 text-sm" value={orderFilters.status_filter} onChange={(e) => setOrderFilters((s) => ({ ...s, status_filter: e.target.value }))}>
                <option value="">All Statuses</option>
                {ORDER_STATUSES.map((status) => <option key={status} value={status}>{titleCase(status)}</option>)}
              </select>
              <button
                onClick={async () => {
                  const { data } = await adminService.listOrders(orderFilters);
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
                        {order.customer_name || customerMap.get(order.customer_id)?.name} | {formatPrice(order.total)}
                      </p>
                    </div>
                    <div className="flex flex-wrap gap-2">
                      <select className="rounded-lg border border-brand-200 px-2 py-1 text-xs" value={order.status} onChange={async (e) => { await adminService.updateOrder(order.id, { status: e.target.value }); await loadAll(); }}>
                        {ORDER_STATUSES.map((status) => <option key={status} value={status}>{titleCase(status)}</option>)}
                      </select>
                      <select className="rounded-lg border border-brand-200 px-2 py-1 text-xs" value={order.payment_status} onChange={async (e) => { await adminService.updateOrder(order.id, { payment_status: e.target.value }); await loadAll(); }}>
                        {PAYMENT_STATUSES.map((status) => <option key={status} value={status}>{titleCase(status)}</option>)}
                      </select>
                      <button
                        onClick={async () => {
                          if (!window.confirm("Delete order?")) return;
                          await adminService.deleteOrder(order.id);
                          await loadAll();
                        }}
                        className="rounded-lg border border-red-300 px-3 py-1 text-xs text-red-600"
                      >
                        Delete
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {tab === "inventory" && (
        <div className="rounded-2xl border border-brand-100 bg-white p-5 shadow-soft">
          <div className="mb-3 flex flex-wrap gap-2">
            <input className="min-w-[280px] rounded-lg border border-brand-200 px-3 py-2 text-sm" placeholder="Search by product / sku / brand" value={inventorySearch} onChange={(e) => setInventorySearch(e.target.value)} />
            <button onClick={loadAll} className="rounded-lg bg-charcoal px-4 py-2 text-sm font-semibold text-white">Search</button>
          </div>
          <div className="space-y-2">
            {inventory.map((item) => (
              <div key={item.id} className="rounded-lg border border-brand-100 p-3">
                <p className="text-sm font-semibold text-charcoal">{item.name}</p>
                <p className="text-xs text-charcoal/70">SKU: {item.sku} | Stock: {item.stock_quantity}</p>
                <div className="mt-2 flex flex-wrap gap-2">
                  <input
                    type="number"
                    defaultValue={item.stock_quantity}
                    className="w-24 rounded-lg border border-brand-200 px-2 py-1 text-xs"
                    onBlur={async (e) => {
                      const qty = Number(e.target.value || item.stock_quantity);
                      if (qty === item.stock_quantity) return;
                      await adminService.inventoryUpdate(item.id, qty, "Admin stock update");
                      await loadAll();
                    }}
                  />
                  <input
                    type="number"
                    step="0.01"
                    defaultValue={item.discount_price ?? ""}
                    placeholder="Discount price"
                    className="w-28 rounded-lg border border-brand-200 px-2 py-1 text-xs"
                    onBlur={async (e) => {
                      const discount = e.target.value ? Number(e.target.value) : null;
                      await adminService.updateProductOffer(item.id, { discount_price: discount });
                      await loadAll();
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {tab === "offers" && (
        <div className="rounded-2xl border border-brand-100 bg-white p-5 shadow-soft">
          <h2 className="font-display text-2xl text-charcoal">Offers and Discount Controls</h2>
          <p className="mt-2 text-sm text-charcoal/70">
            Use inventory section for product-level offers and stock operations. Coupon controls are available through the coupon APIs.
          </p>
          <div className="mt-4 grid gap-2 md:grid-cols-2">
            {inventory.slice(0, 12).map((item) => (
              <div key={item.id} className="rounded-lg border border-brand-100 p-3">
                <p className="text-sm font-semibold text-charcoal">{item.name}</p>
                <p className="text-xs text-charcoal/70">
                  Price: {formatPrice(item.price)} | Discount: {item.discount_price ? formatPrice(item.discount_price) : "None"}
                </p>
                <button
                  onClick={async () => {
                    const value = window.prompt("Set discount price (0 to remove)", item.discount_price ?? "");
                    if (value === null) return;
                    const discount = Number(value);
                    await adminService.updateProductOffer(item.id, { discount_price: discount > 0 ? discount : null });
                    await loadAll();
                  }}
                  className="mt-2 rounded-full border border-brand-200 px-3 py-1 text-xs"
                >
                  Update Offer
                </button>
              </div>
            ))}
          </div>
        </div>
      )}
    </DashboardLayout>
  );
}
