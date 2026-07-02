import { api } from "./api";

export const productService = {
  listProducts: (params = {}) => api.get("/products", { params }),
  getProduct: (id) => api.get(`/products/${id}`),
  listCategories: () => api.get("/categories"),
  createProduct: (payload) => api.post("/products", payload),
  updateProduct: (id, payload) => api.patch(`/products/${id}`, payload),
  lowStockProducts: () => api.get("/products/admin/low-stock"),
};
