import { useState } from "react";
import PageHero from "../components/PageHero";
import { contentService } from "../services/contentService";

export default function ContactPage() {
  const [form, setForm] = useState({ name: "", email: "", subject: "", message: "" });

  const submit = async (e) => {
    e.preventDefault();
    await contentService.submitContact(form);
    alert("Message submitted");
    setForm({ name: "", email: "", subject: "", message: "" });
  };

  return (
    <div>
      <PageHero title="Contact Us" subtitle="Reach our support team or visit our flagship footwear store." />
      <div className="mx-auto grid max-w-7xl gap-6 px-4 py-8 lg:grid-cols-2 sm:px-6">
        <form onSubmit={submit} className="space-y-3 rounded-2xl border border-brand-100 bg-white p-5 shadow-soft">
          <h2 className="font-display text-2xl text-charcoal">Send a message</h2>
          <input className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm" placeholder="Name" value={form.name} onChange={(e) => setForm((s) => ({ ...s, name: e.target.value }))} required />
          <input className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm" placeholder="Email" type="email" value={form.email} onChange={(e) => setForm((s) => ({ ...s, email: e.target.value }))} required />
          <input className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm" placeholder="Subject" value={form.subject} onChange={(e) => setForm((s) => ({ ...s, subject: e.target.value }))} required />
          <textarea className="h-36 w-full rounded-lg border border-brand-200 px-3 py-2 text-sm" placeholder="Message" value={form.message} onChange={(e) => setForm((s) => ({ ...s, message: e.target.value }))} required />
          <button className="w-full rounded-full bg-charcoal px-4 py-3 text-sm font-semibold text-white hover:bg-brand-700">Submit</button>
        </form>

        <div className="overflow-hidden rounded-2xl border border-brand-100 bg-white shadow-soft">
          <iframe
            title="Store Location"
            src="https://www.google.com/maps?q=MG%20Road%20Bengaluru&output=embed"
            className="h-full min-h-[400px] w-full"
            loading="lazy"
          />
        </div>
      </div>
    </div>
  );
}
