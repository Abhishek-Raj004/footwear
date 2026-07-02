import { useState } from "react";
import { useSearchParams } from "react-router-dom";
import { authService } from "../services/authService";

export default function ActivateEmployeePage() {
  const [searchParams] = useSearchParams();
  const token = searchParams.get("token") || "";
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");

  const submit = async (e) => {
    e.preventDefault();
    const { data } = await authService.activateEmployee(token, password);
    setMessage(data.message);
  };

  return (
    <div className="mx-auto my-12 max-w-md rounded-2xl border border-brand-100 bg-white p-6 shadow-soft">
      <h1 className="font-display text-3xl text-charcoal">Activate Employee Account</h1>
      <p className="mt-1 text-sm text-charcoal/60">Set your password to activate your staff account.</p>
      <form onSubmit={submit} className="mt-5 space-y-3">
        <input className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm" type="password" placeholder="New password" value={password} onChange={(e) => setPassword(e.target.value)} required />
        <button className="w-full rounded-full bg-charcoal px-4 py-3 text-sm font-semibold text-white hover:bg-brand-700">Activate Account</button>
      </form>
      {message && <p className="mt-3 text-sm text-brand-700">{message}</p>}
    </div>
  );
}
