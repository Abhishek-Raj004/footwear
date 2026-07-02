/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      fontFamily: {
        display: ["Space Grotesk", "sans-serif"],
        body: ["Poppins", "sans-serif"],
      },
      colors: {
        brand: {
          50: "#f5f7f2",
          100: "#e8eddc",
          200: "#d2ddb8",
          300: "#b6c885",
          400: "#95ad5d",
          500: "#728c41",
          600: "#5a7034",
          700: "#465a2b",
          800: "#384924",
          900: "#313f22"
        },
        charcoal: "#20242f",
        sand: "#efe4d2",
        clay: "#bc785f"
      },
      boxShadow: {
        soft: "0 16px 45px -24px rgba(24, 37, 25, 0.45)",
      },
      backgroundImage: {
        "hero-texture": "radial-gradient(circle at 12% 12%, rgba(239,228,210,0.9) 0, rgba(239,228,210,0.1) 35%), radial-gradient(circle at 88% 80%, rgba(188,120,95,0.24) 0, rgba(188,120,95,0.03) 38%)",
      },
    },
  },
  plugins: [],
};
