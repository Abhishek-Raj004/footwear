import { Link } from "react-router-dom";

export default function NotFoundPage() {
  return (
    <div className="mx-auto my-20 max-w-lg rounded-2xl border border-brand-100 bg-white p-8 text-center shadow-soft">
      <h1 className="font-display text-5xl text-charcoal">404</h1>
      <p className="mt-2 text-sm text-charcoal/70">The page you are looking for does not exist.</p>
      <Link to="/" className="mt-5 inline-block rounded-full bg-charcoal px-5 py-3 text-sm font-semibold text-white hover:bg-brand-700">
        Back Home
      </Link>
    </div>
  );
}
