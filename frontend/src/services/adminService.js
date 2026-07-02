import { api } from "./api";

export const adminService = {
  analytics: () => api.get("/admin/analytics"),
  employeeAnalytics: () => api.get("/employee/analytics"),
  createEmployee: (payload) => api.post("/admin/employees", payload),
  listEmployees: () => api.get("/admin/employees"),
  updateEmployee: (employeeId, payload) => api.patch(`/admin/employees/${employeeId}`, payload),
  deleteEmployee: (employeeId) => api.delete(`/admin/employees/${employeeId}`),
  resetEmployeePassword: (employeeId) => api.post(`/admin/employees/${employeeId}/reset-password`),

  createCustomer: (payload) => api.post("/admin/customers", payload),
  listCustomers: (query) => api.get("/admin/customers", { params: { query: query || undefined } }),
  customerDetail: (customerId) => api.get(`/admin/customers/${customerId}`),
  updateCustomer: (customerId, payload) => api.patch(`/admin/customers/${customerId}`, payload),
  deleteCustomer: (customerId) => api.delete(`/admin/customers/${customerId}`),
  blockCustomer: (customerId, block) =>
    api.patch(`/admin/customers/${customerId}/block`, null, { params: { block } }),
  resetCustomerPassword: (customerId) => api.post(`/admin/customers/${customerId}/reset-password`),

  listOrders: (params) => api.get("/admin/orders", { params }),
  createOrder: (payload) => api.post("/admin/orders", payload),
  updateOrder: (orderId, payload) => api.patch(`/admin/orders/${orderId}`, payload),
  deleteOrder: (orderId) => api.delete(`/admin/orders/${orderId}`),
  orderInsights: () => api.get("/admin/orders/insights"),

  inventoryUpdate: (productId, quantity, reason) =>
    api.patch(`/admin/inventory/${productId}`, null, { params: { quantity, reason } }),
  inventoryOverview: (search) => api.get("/admin/inventory", { params: { search: search || undefined } }),
  updateProductOffer: (productId, payload) =>
    api.patch(`/admin/products/${productId}/offer`, null, { params: payload }),

  employeeOrders: () => api.get("/employee/orders"),
  employeeUpdateOrderStatus: (id, orderStatusText) =>
    api.patch(`/employee/orders/${id}/status`, null, { params: { order_status_text: orderStatusText } }),
  employeeAddShipment: (id, carrier, trackingNumber) =>
    api.post(`/employee/orders/${id}/shipment`, null, { params: { carrier, tracking_number: trackingNumber } }),
};
