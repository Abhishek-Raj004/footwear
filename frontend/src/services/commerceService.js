import { api } from "./api";

export const commerceService = {
  getWishlist: () => api.get("/wishlist"),
  addWishlist: (productId) => api.post("/wishlist", { product_id: productId }),
  removeWishlist: (productId) => api.delete(`/wishlist/${productId}`),
  moveWishlistToCart: (productId) => api.post(`/wishlist/${productId}/move-to-cart`),

  getCart: (couponCode) => api.get("/cart", { params: { coupon_code: couponCode || undefined } }),
  addToCart: (payload) => api.post("/cart", payload),
  updateCartItem: (id, quantity) => api.patch(`/cart/${id}`, { quantity }),
  removeCartItem: (id) => api.delete(`/cart/${id}`),

  checkout: (payload) => api.post("/orders/checkout", payload),
  listOrders: (params) => api.get("/orders", { params }),
  getOrder: (id) => api.get(`/orders/${id}`),
  trackOrder: (orderNumber) => api.get(`/orders/track/${orderNumber}`),
  updateOrderStatus: (id, status) => api.patch(`/orders/${id}/status`, { status }),
  assignOrder: (id, employeeId) => api.patch(`/orders/${id}/assign`, { employee_id: employeeId }),
  addShipment: (id, carrier, trackingNumber) =>
    api.post(`/orders/${id}/shipment`, null, { params: { carrier, tracking_number: trackingNumber } }),

  createPaymentIntent: (orderId, provider) => api.post("/payments/intent", { order_id: orderId, provider }),

  listCoupons: () => api.get("/coupons"),
  createCoupon: (payload) => api.post("/coupons", payload),
};
