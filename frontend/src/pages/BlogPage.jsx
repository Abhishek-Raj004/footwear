import { useEffect, useState } from "react";
import PageHero from "../components/PageHero";
import { contentService } from "../services/contentService";

export default function BlogPage() {
  const [posts, setPosts] = useState([]);

  useEffect(() => {
    contentService
      .listPosts()
      .then((res) => setPosts(res.data || []))
      .catch(() => undefined);
  }, []);

  return (
    <div>
      <PageHero title="Style Journal" subtitle="Footwear care, trends, guides, and styling inspiration." />
      <div className="mx-auto grid max-w-7xl gap-5 px-4 py-8 sm:grid-cols-2 sm:px-6 lg:grid-cols-3">
        {posts.map((post) => (
          <article key={post.id} className="rounded-2xl border border-brand-100 bg-white p-5 shadow-soft">
            <p className="text-xs uppercase tracking-wide text-charcoal/50">{post.is_featured ? "Featured" : "Article"}</p>
            <h2 className="mt-2 font-display text-2xl text-charcoal">{post.title}</h2>
            <p className="mt-2 text-sm text-charcoal/70">{post.excerpt || post.content.slice(0, 140)}...</p>
            <p className="mt-4 text-xs text-charcoal/50">{new Date(post.created_at).toLocaleDateString()}</p>
          </article>
        ))}
        {!posts.length && <p className="rounded-xl border border-brand-100 bg-white p-5 text-sm text-charcoal/60">No posts published yet.</p>}
      </div>
    </div>
  );
}
