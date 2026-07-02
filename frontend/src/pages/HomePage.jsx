import { ArrowRight } from "lucide-react";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import ProductCard from "../components/ProductCard";
import { commerceService } from "../services/commerceService";
import { productService } from "../services/productService";

export default function HomePage() {
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);

  useEffect(() => {
    const load = async () => {
      const [productsRes, categoriesRes] = await Promise.all([
        productService.listProducts({ page: 1, page_size: 8 }),
        productService.listCategories(),
      ]);
      setProducts(productsRes.data.items || []);
      setCategories(categoriesRes.data || []);
    };
    load().catch(() => undefined);
  }, []);

  const handleQuickAdd = async (productId) => {
    try {
      await commerceService.addToCart({ product_id: productId, quantity: 1 });
      alert("Added to cart");
    } catch {
      alert("Please login as customer to add items");
    }
  };

  const handleWishlist = async (productId) => {
    try {
      await commerceService.addWishlist(productId);
      alert("Added to wishlist");
    } catch {
      alert("Please login as customer");
    }
  };

  return (
    <div>
      <section className="bg-hero-texture">
        <div className="mx-auto grid max-w-7xl items-center gap-10 px-4 py-16 sm:px-6 lg:grid-cols-2">
          <div className="space-y-5">
            <span className="inline-flex rounded-full border border-brand-300 bg-brand-50 px-3 py-1 text-xs font-semibold uppercase tracking-wide text-brand-700">
              New Season Drop
            </span>
            <h1 className="font-display text-5xl leading-tight text-charcoal sm:text-6xl">
              Crafted for movement. <span className="text-clay">Built for style.</span>
            </h1>
            <p className="max-w-xl text-sm text-charcoal/70 sm:text-base">
              Discover premium sneakers, running shoes, formal pairs, and all-terrain favorites with secure checkout,
              fast delivery, and real-time order tracking.
            </p>
            <div className="flex flex-wrap gap-3">
              <Link to="/shop" className="inline-flex items-center gap-2 rounded-full bg-charcoal px-5 py-3 text-sm font-semibold text-white hover:bg-brand-700">
                Shop Collection <ArrowRight size={16} />
              </Link>
              <Link to="/about" className="rounded-full border border-brand-200 px-5 py-3 text-sm font-semibold text-charcoal hover:bg-brand-50">
                Our Story
              </Link>
            </div>
          </div>
          <div className="relative">
            <div className="absolute -inset-6 -z-10 rounded-3xl bg-gradient-to-br from-sand/70 via-brand-100/60 to-clay/25 blur-2xl" />
            <img
              src="https://images.unsplash.com/photo-1525966222134-fcfa99b8ae77?auto=format&fit=crop&w=1200&q=80"
              alt="Footwear collection"
              className="h-[480px] w-full rounded-3xl object-cover shadow-soft"
            />
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-4 py-12 sm:px-6">
        <div className="mb-6 flex items-center justify-between">
          <h2 className="font-display text-3xl text-charcoal">Shop By Category</h2>
          <Link to="/shop" className="text-sm font-semibold text-brand-700">
            View all
          </Link>
        </div>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {categories.slice(0, 8).map((category) => (
            <Link
              key={category.id}
              to={`/shop?category=${category.slug}`}
              className="rounded-2xl border border-brand-100 bg-white p-5 shadow-soft transition hover:-translate-y-1"
            >
              <p className="text-xs uppercase tracking-widest text-charcoal/50">Collection</p>
              <h3 className="mt-2 font-display text-xl text-charcoal">{category.name}</h3>
              <p className="mt-2 text-sm text-charcoal/60">{category.description || "Premium picks curated for comfort."}</p>
            </Link>
          ))}
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-4 pb-14 sm:px-6">
        <div className="mb-6 flex items-center justify-between">
          <h2 className="font-display text-3xl text-charcoal">Featured Footwear</h2>
          <Link to="/shop" className="text-sm font-semibold text-brand-700">
            Explore all
          </Link>
        </div>
        <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-4">
          {products.map((product) => (
            <ProductCard
              key={product.id}
              product={product}
              onAddCart={() => handleQuickAdd(product.id)}
              onWishlist={() => handleWishlist(product.id)}
            />
          ))}
        </div>
      </section>
    </div>
  );
}
