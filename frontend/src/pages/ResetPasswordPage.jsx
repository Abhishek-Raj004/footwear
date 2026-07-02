import { useState } from "react";
import { useSearchParams } from "react-router-dom";
import { authService } from "../services/authService";

export default function ResetPasswordPage() {
  const [searchParams] = useSearchParams();
  const token = searchParams.get("token") || "";
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const submit = async (e) => {
    e.preventDefault();
    try {
      const { data } = await authService.resetPassword(token, password);
      setMessage(data.message);
      setError("");
    } catch (err) {
      setError(err.response?.data?.detail || "Reset failed");
    }
  };

  return (
    <div className="mx-auto my-12 max-w-md rounded-2xl border border-brand-100 bg-white p-6 shadow-soft">
      <h1 className="font-display text-3xl text-charcoal">Reset Password</h1>
      <form onSubmit={submit} className="mt-5 space-y-3">
        <input className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm" type="password" placeholder="New password" value={password} onChange={(e) => setPassword(e.target.value)} required />
        <button className="w-full rounded-full bg-charcoal px-4 py-3 text-sm font-semibold text-white hover:bg-brand-700">Reset Password</button>
      </form>
      {message && <p className="mt-3 text-sm text-brand-700">{message}</p>}
      {error && <p className="mt-3 text-sm text-red-600">{error}</p>}
    </div>
  );
}
