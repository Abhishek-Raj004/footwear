import { Star } from "lucide-react";
import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { commerceService } from "../services/commerceService";
import { productService } from "../services/productService";
import { formatPrice } from "../utils/format";

export default function ProductDetailsPage() {
  const { productId } = useParams();
  const [product, setProduct] = useState(null);
  const [quantity, setQuantity] = useState(1);
  const [size, setSize] = useState("");
  const [color, setColor] = useState("");

  useEffect(() => {
    productService
      .getProduct(productId)
      .then((res) => setProduct(res.data))
      .catch(() => undefined);
  }, [productId]);

  if (!product) return <div className="mx-auto max-w-7xl px-4 py-16">Loading product...</div>;

  const image = product.images?.[0]?.image_url || "https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=1200&q=80";

  const addToCart = async () => {
    try {
      await commerceService.addToCart({
        product_id: product.id,
        quantity,
        selected_size: size || undefined,
        selected_color: color || undefined,
      });
      alert("Added to cart");
    } catch {
      alert("Please login as customer");
    }
  };

  return (
    <div className="mx-auto grid max-w-7xl gap-8 px-4 py-10 lg:grid-cols-2 sm:px-6">
      <img src={image} alt={product.name} className="h-[500px] w-full rounded-3xl object-cover shadow-soft" />
      <div className="space-y-5">
        <p className="text-xs uppercase tracking-widest text-charcoal/50">{product.brand}</p>
        <h1 className="font-display text-4xl text-charcoal">{product.name}</h1>
        <div className="flex items-center gap-2 text-sm text-charcoal/70">
          <Star className="fill-amber-400 text-amber-400" size={16} />
          {product.rating_avg} ({product.rating_count} reviews)
        </div>
        <p className="text-sm leading-relaxed text-charcoal/80">{product.description}</p>
        <div className="flex items-center gap-3">
          <span className="text-3xl font-semibold text-brand-700">{formatPrice(product.discount_price || product.price)}</span>
          {product.discount_price && <span className="text-sm text-charcoal/50 line-through">{formatPrice(product.price)}</span>}
        </div>
        <div className="grid gap-3 sm:grid-cols-2">
          <select className="rounded-lg border border-brand-200 px-3 py-2 text-sm" value={size} onChange={(e) => setSize(e.target.value)}>
            <option value="">Select size</option>
            {(product.sizes || []).map((s) => (
              <option key={s} value={s}>
                {s}
              </option>
            ))}
          </select>
          <select className="rounded-lg border border-brand-200 px-3 py-2 text-sm" value={color} onChange={(e) => setColor(e.target.value)}>
            <option value="">Select color</option>
            {(product.colors || []).map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </select>
        </div>
        <div className="flex items-center gap-3">
          <input
            type="number"
            min={1}
            max={20}
            value={quantity}
            onChange={(e) => setQuantity(Number(e.target.value || 1))}
            className="w-24 rounded-lg border border-brand-200 px-3 py-2"
          />
          <button onClick={addToCart} className="rounded-full bg-charcoal px-6 py-3 text-sm font-semibold text-white hover:bg-brand-700">
            Add to Cart
          </button>
          <button
            onClick={() => commerceService.addWishlist(product.id)}
            className="rounded-full border border-brand-200 px-6 py-3 text-sm font-semibold text-charcoal hover:bg-brand-50"
          >
            Wishlist
          </button>
        </div>
        {product.low_stock && <p className="text-sm font-semibold text-red-600">Hurry, only few items left in stock.</p>}
      </div>
    </div>
  );
}
