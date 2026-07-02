import { useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";
import PageHero from "../components/PageHero";
import ProductCard from "../components/ProductCard";
import { commerceService } from "../services/commerceService";
import { productService } from "../services/productService";

export default function ShopPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [filters, setFilters] = useState({
    category: searchParams.get("category") || "",
    min_price: "",
    max_price: "",
    size: "",
    color: "",
    brand: "",
    rating: "",
    sort: "newest",
  });

  const queryParams = useMemo(() => {
    const payload = { ...filters, page: 1, page_size: 24 };
    Object.keys(payload).forEach((key) => {
      if (!payload[key]) delete payload[key];
    });
    return payload;
  }, [filters]);

  useEffect(() => {
    const load = async () => {
      const [productsRes, categoriesRes] = await Promise.all([
        productService.listProducts(queryParams),
        productService.listCategories(),
      ]);
      setProducts(productsRes.data.items || []);
      setCategories(categoriesRes.data || []);
    };
    load().catch(() => undefined);
  }, [queryParams]);

  useEffect(() => {
    if (filters.category) setSearchParams({ category: filters.category });
    else setSearchParams({});
  }, [filters.category, setSearchParams]);

  const onFilterChange = (key, value) => setFilters((prev) => ({ ...prev, [key]: value }));

  const addToCart = async (productId) => {
    try {
      await commerceService.addToCart({ product_id: productId, quantity: 1 });
      alert("Added to cart");
    } catch {
      alert("Please login as customer");
    }
  };

  return (
    <div>
      <PageHero title="Shop Footwear" subtitle="Filter by category, price, size, color, brand, and rating." />
      <div className="mx-auto grid max-w-7xl gap-6 px-4 py-10 lg:grid-cols-[280px_1fr] sm:px-6">
        <aside className="space-y-4 rounded-2xl border border-brand-100 bg-white p-4 shadow-soft">
          <h3 className="font-display text-xl text-charcoal">Filters</h3>
          <select
            className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm"
            value={filters.category}
            onChange={(e) => onFilterChange("category", e.target.value)}
          >
            <option value="">All Categories</option>
            {categories.map((cat) => (
              <option key={cat.id} value={cat.slug}>
                {cat.name}
              </option>
            ))}
          </select>
          <div className="grid grid-cols-2 gap-2">
            <input
              placeholder="Min price"
              value={filters.min_price}
              onChange={(e) => onFilterChange("min_price", e.target.value)}
              className="rounded-lg border border-brand-200 px-3 py-2 text-sm"
            />
            <input
              placeholder="Max price"
              value={filters.max_price}
              onChange={(e) => onFilterChange("max_price", e.target.value)}
              className="rounded-lg border border-brand-200 px-3 py-2 text-sm"
            />
          </div>
          <input
            placeholder="Size (e.g. 9)"
            value={filters.size}
            onChange={(e) => onFilterChange("size", e.target.value)}
            className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm"
          />
          <input
            placeholder="Color"
            value={filters.color}
            onChange={(e) => onFilterChange("color", e.target.value)}
            className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm"
          />
          <input
            placeholder="Brand"
            value={filters.brand}
            onChange={(e) => onFilterChange("brand", e.target.value)}
            className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm"
          />
          <select
            className="w-full rounded-lg border border-brand-200 px-3 py-2 text-sm"
            value={filters.sort}
            onChange={(e) => onFilterChange("sort", e.target.value)}
          >
            <option value="newest">Newest</option>
            <option value="price_asc">Price: Low to High</option>
            <option value="price_desc">Price: High to Low</option>
            <option value="best_selling">Best Selling</option>
          </select>
        </aside>

        <section>
          <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-3">
            {products.map((product) => (
              <ProductCard
                key={product.id}
                product={product}
                onAddCart={() => addToCart(product.id)}
                onWishlist={() => commerceService.addWishlist(product.id)}
              />
            ))}
          </div>
          {!products.length && <p className="rounded-xl border border-brand-100 bg-white p-6 text-sm text-charcoal/60">No products found for selected filters.</p>}
        </section>
      </div>
    </div>
  );
}
