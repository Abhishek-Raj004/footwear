export function formatPrice(value) {
  const amount = Number(value || 0);
  return `Rs. ${amount.toFixed(2)}`;
}

export function titleCase(value) {
  return String(value || "")
    .split("_")
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(" ");
}
