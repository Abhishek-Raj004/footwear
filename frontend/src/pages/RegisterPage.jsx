import { useState } from "react";
import { Link } from "react-router-dom";
import { authService } from "../services/authService";

export default function RegisterPage() {
  const [form, setForm] = useState({ name: "", email: "", password: "", phone: "" });
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const onSubmit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      const { data } = await authService.register(form);
      setMessage(data.message || "Registration successful. Check your email.");
      setForm({ name: "", email: "", password: "", phone: "" });
    } catch (err) {
      setError(err.response?.data?.detail || "Registration failed");
    }
  };

  return (
    <div className="mx-auto my-12 max-w-md rounded-2xl border border-brand-100 bg-white p-6 shadow-soft">
      <h1 className="font-display text-3xl text-charcoal">Create Customer Account</h1>
      <p className="mt-1 text-sm text-charcoal/60">Only customer accounts can be registered publicly.</p>
      <form onSubmit={onSubmit} className="mt-5 space-y-3">
        <input className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm" placeholder="Name" value={form.name} onChange={(e) => setForm((s) => ({ ...s, name: e.target.value }))} required />
        <input className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm" placeholder="Email" type="email" value={form.email} onChange={(e) => setForm((s) => ({ ...s, email: e.target.value }))} required />
        <input className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm" placeholder="Phone" value={form.phone} onChange={(e) => setForm((s) => ({ ...s, phone: e.target.value }))} />
        <input className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm" placeholder="Password" type="password" value={form.password} onChange={(e) => setForm((s) => ({ ...s, password: e.target.value }))} required />
        {message && <p className="text-sm text-brand-700">{message}</p>}
        {error && <p className="text-sm text-red-600">{error}</p>}
        <button className="w-full rounded-full bg-charcoal px-4 py-3 text-sm font-semibold text-white hover:bg-brand-700">Register</button>
      </form>
      <p className="mt-3 text-sm text-charcoal/60">
        Already have an account? <Link className="text-brand-700" to="/login">Login</Link>
      </p>
    </div>
  );
}
