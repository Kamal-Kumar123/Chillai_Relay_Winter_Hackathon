/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        navy: { DEFAULT: '#0B1728', light: '#1A2A42', dark: '#060D18' },
        glacier: { DEFAULT: '#38BDF8', light: '#7DD3FC', dark: '#0EA5E9' },
        winter: { DEFAULT: '#F8FAFC', dark: '#E2E8F0' },
        slate: { DEFAULT: '#64748B' },
        teal: { DEFAULT: '#14B8A6', light: '#5EEAD4', dark: '#0D9488' },
        success: '#22C55E',
        warning: '#F59E0B',
        critical: '#EF4444',
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
