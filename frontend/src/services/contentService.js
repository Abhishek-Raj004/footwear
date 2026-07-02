import { api } from "./api";

export const contentService = {
  listPosts: () => api.get("/blog/posts"),
  getPost: (slug) => api.get(`/blog/posts/${slug}`),
  createPost: (payload) => api.post("/blog/posts", payload),
  submitContact: (payload) => api.post("/contact", payload),
};
