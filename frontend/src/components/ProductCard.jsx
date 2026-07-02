import { Heart } from "lucide-react";
import { Link } from "react-router-dom";

export default function ProductCard({ product, onWishlist, onAddCart }) {
  const image = product.images?.[0]?.image_url || "https://images.unsplash.com/photo-1511556532299-8f662fc26c06?auto=format&fit=crop&w=800&q=80";
  const price = Number(product.discount_price || product.price || 0);
  const oldPrice = product.discount_price ? Number(product.price) : null;

  return (
    <article className="group overflow-hidden rounded-2xl border border-brand-100 bg-white shadow-soft transition hover:-translate-y-1">
      <Link to={`/product/${product.id}`} className="block overflow-hidden">
        <img
          src={image}
          alt={product.name}
          className="h-56 w-full object-cover transition duration-300 group-hover:scale-105"
        />
      </Link>
      <div className="space-y-2 p-4">
        <div className="flex items-start justify-between gap-2">
          <div>
            <p className="text-xs uppercase tracking-wide text-charcoal/50">{product.brand}</p>
            <h3 className="line-clamp-1 font-display text-lg text-charcoal">{product.name}</h3>
          </div>
          <button onClick={onWishlist} className="rounded-full border border-brand-100 p-2 text-charcoal hover:bg-brand-50">
            <Heart size={16} />
          </button>
        </div>
        <div className="flex items-center gap-2">
          <span className="text-lg font-semibold text-brand-700">Rs. {price.toFixed(2)}</span>
          {oldPrice && <span className="text-sm text-charcoal/50 line-through">Rs. {oldPrice.toFixed(2)}</span>}
        </div>
        <div className="flex items-center justify-between">
          <span className={`text-xs font-medium ${product.low_stock ? "text-red-600" : "text-brand-700"}`}>
            {product.low_stock ? "Low stock" : "In stock"}
          </span>
          <button onClick={onAddCart} className="rounded-full bg-charcoal px-4 py-2 text-xs font-semibold text-white hover:bg-brand-700">
            Add to Cart
          </button>
        </div>
      </div>
    </article>
  );
}
