import { Menu, ShoppingBag, UserRound, X } from "lucide-react";
import { useState } from "react";
import { Link, NavLink } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const navItems = [
  { label: "Home", to: "/" },
  { label: "Shop", to: "/shop" },
  { label: "Blog", to: "/blog" },
  { label: "About", to: "/about" },
  { label: "Contact", to: "/contact" },
];

export default function Navbar() {
  const [open, setOpen] = useState(false);
  const { user, logout, isAuthenticated } = useAuth();

  return (
    <header className="sticky top-0 z-40 border-b border-brand-100 bg-white/85 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-4 sm:px-6">
        <Link to="/" className="font-display text-2xl font-semibold text-charcoal">
          Terra<span className="text-clay">Sole</span>
        </Link>

        <nav className="hidden items-center gap-6 md:flex">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `text-sm font-medium transition ${isActive ? "text-brand-700" : "text-charcoal/80 hover:text-brand-700"}`
              }
            >
              {item.label}
            </NavLink>
          ))}
        </nav>

        <div className="hidden items-center gap-3 md:flex">
          <Link to="/wishlist" className="rounded-full border border-brand-200 p-2 text-charcoal hover:bg-brand-50">
            <ShoppingBag size={18} />
          </Link>
          {isAuthenticated ? (
            <>
              <Link
                to={user?.role === "admin" ? "/admin/dashboard" : user?.role === "employee" ? "/employee/dashboard" : "/dashboard"}
                className="rounded-full border border-brand-200 p-2 text-charcoal hover:bg-brand-50"
              >
                <UserRound size={18} />
              </Link>
              <button
                onClick={logout}
                className="rounded-full bg-charcoal px-4 py-2 text-sm font-medium text-white transition hover:bg-brand-700"
              >
                Logout
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="text-sm font-medium text-charcoal hover:text-brand-700">
                Login
              </Link>
              <Link to="/register" className="rounded-full bg-charcoal px-4 py-2 text-sm font-medium text-white hover:bg-brand-700">
                Register
              </Link>
            </>
          )}
        </div>

        <button className="rounded-md p-2 text-charcoal md:hidden" onClick={() => setOpen((v) => !v)}>
          {open ? <X size={20} /> : <Menu size={20} />}
        </button>
      </div>

      {open && (
        <div className="border-t border-brand-100 px-4 py-4 md:hidden">
          <div className="flex flex-col gap-3">
            {navItems.map((item) => (
              <Link key={item.to} to={item.to} onClick={() => setOpen(false)} className="text-sm font-medium text-charcoal/85">
                {item.label}
              </Link>
            ))}
            <Link to="/cart" onClick={() => setOpen(false)} className="text-sm font-medium text-charcoal/85">
              Cart
            </Link>
            <Link to="/wishlist" onClick={() => setOpen(false)} className="text-sm font-medium text-charcoal/85">
              Wishlist
            </Link>
            {isAuthenticated ? (
              <button
                onClick={() => {
                  logout();
                  setOpen(false);
                }}
                className="rounded-md bg-charcoal px-3 py-2 text-sm font-medium text-white"
              >
                Logout
              </button>
            ) : (
              <Link to="/login" onClick={() => setOpen(false)} className="rounded-md bg-charcoal px-3 py-2 text-center text-sm font-medium text-white">
                Login
              </Link>
            )}
          </div>
        </div>
      )}
    </header>
  );
}
