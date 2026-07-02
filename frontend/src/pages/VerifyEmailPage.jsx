import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { authService } from "../services/authService";

export default function VerifyEmailPage() {
  const [searchParams] = useSearchParams();
  const [message, setMessage] = useState("Verifying your email...");
  const token = searchParams.get("token") || "";

  useEffect(() => {
    authService
      .verifyEmail(token)
      .then((res) => setMessage(res.data.message || "Email verified"))
      .catch((err) => setMessage(err.response?.data?.detail || "Verification failed"));
  }, [token]);

  return (
    <div className="mx-auto my-16 max-w-md rounded-2xl border border-brand-100 bg-white p-6 text-center shadow-soft">
      <h1 className="font-display text-3xl text-charcoal">Email Verification</h1>
      <p className="mt-3 text-sm text-charcoal/70">{message}</p>
    </div>
  );
}
