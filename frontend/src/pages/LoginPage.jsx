import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function LoginPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const { login, loading } = useAuth();
  const [form, setForm] = useState({ email: "", password: "" });
  const [error, setError] = useState("");

  const onSubmit = async (e) => {
    e.preventDefault();
    try {
      const user = await login(form);
      const target =
        location.state?.from?.pathname ||
        (user.role === "admin" ? "/admin/dashboard" : user.role === "employee" ? "/employee/dashboard" : "/dashboard");
      navigate(target, { replace: true });
    } catch (err) {
      setError(err.response?.data?.detail || "Login failed");
    }
  };

  return (
    <div className="mx-auto my-12 max-w-md rounded-2xl border border-brand-100 bg-white p-6 shadow-soft">
      <h1 className="font-display text-3xl text-charcoal">Welcome Back</h1>
      <p className="mt-1 text-sm text-charcoal/60">Login with your verified account.</p>
      <form onSubmit={onSubmit} className="mt-5 space-y-3">
        <input className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm" placeholder="Email" type="email" value={form.email} onChange={(e) => setForm((s) => ({ ...s, email: e.target.value }))} required />
        <input className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm" placeholder="Password" type="password" value={form.password} onChange={(e) => setForm((s) => ({ ...s, password: e.target.value }))} required />
        {error && <p className="text-sm text-red-600">{error}</p>}
        <button disabled={loading} className="w-full rounded-full bg-charcoal px-4 py-3 text-sm font-semibold text-white hover:bg-brand-700 disabled:opacity-50">
          {loading ? "Signing in..." : "Login"}
        </button>
      </form>
      <div className="mt-3 flex items-center justify-between text-sm">
        <Link to="/register" className="text-brand-700">Create account</Link>
        <Link to="/forgot-password" className="text-brand-700">Forgot password</Link>
      </div>
    </div>
  );
}
