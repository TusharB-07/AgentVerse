/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./src//*.{js,jsx,ts,tsx}",
    "./public/index.html"
  ],
  theme: {
    extend: {
      colors: {
        primary: '#00F5D4', // Cyan for buttons and highlights
        secondary: '#3BE3FF', // Lighter cyan for secondary elements
        background: '#0A0F1E', // Dark background
        success: '#AFD06E', // Green for stats (e.g., 500+, 10K+, 99%)
        accent: '#437118', // Darker green for contrast
        cream: '#F5F308', // Unused but retained
        surface: '#111827', // Dark surface for cards or sections
        text: '#E6F1FF' // Light text color
      },
      boxShadow: {
        glow: "0 0 20px rgba(0, 245, 212, 0.6)", // Glow effect for cyan elements
        "glow-blue": "0 0 20px rgba(59, 227, 255, 0.6)" // Glow effect for lighter cyan
      },
      fontFamily: {
        sans: ["Inter", "Poppins", "Space Grotesk", "sans-serif"] // Modern sans-serif fonts
      },
      animation: {
        'bounce': 'bounce 1.4s infinite ease-in-out both',
        'spin': 'spin 1s linear infinite',
      }
    }
  },
  plugins: [],
};