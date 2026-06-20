/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        brand: { DEFAULT: "#10B981", dark: "#059669" },
        surface: { DEFAULT: "#0a0f0a", card: "#111811", border: "#1a2e1a" },
        text: { primary: "#e8f0e8", secondary: "#6b8a6b" },
      },
    },
  },
  plugins: [],
}
