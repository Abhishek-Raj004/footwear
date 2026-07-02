import { useState } from "react";
import { authService } from "../services/authService";

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [message, setMessage] = useState("");

  const submit = async (e) => {
    e.preventDefault();
    const { data } = await authService.forgotPassword(email);
    setMessage(data.message);
    setEmail("");
  };

  return (
    <div className="mx-auto my-12 max-w-md rounded-2xl border border-brand-100 bg-white p-6 shadow-soft">
      <h1 className="font-display text-3xl text-charcoal">Forgot Password</h1>
      <p className="mt-1 text-sm text-charcoal/60">We will send a secure reset link to your email.</p>
      <form onSubmit={submit} className="mt-5 space-y-3">
        <input className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm" placeholder="Email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
        <button className="w-full rounded-full bg-charcoal px-4 py-3 text-sm font-semibold text-white hover:bg-brand-700">Send Reset Link</button>
      </form>
      {message && <p className="mt-3 text-sm text-brand-700">{message}</p>}
    </div>
  );
}
