import { api } from "./api";

export const authService = {
  register: (payload) => api.post("/auth/register", payload),
  verifyEmail: (token) => api.post("/auth/verify-email", { token }),
  login: (payload) => api.post("/auth/login", payload),
  forgotPassword: (email) => api.post("/auth/forgot-password", { email }),
  resetPassword: (token, newPassword) =>
    api.post("/auth/reset-password", { token, new_password: newPassword }),
  activateEmployee: (token, newPassword) =>
    api.post("/auth/activate-employee", { token, new_password: newPassword }),
  me: () => api.get("/users/me"),
};
