/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          primary: '#0F52BA',
          hover: '#0A3C8A',
          accent: '#008080',
        },
        surface: {
          bg: '#F8F9FA',
          card: '#FFFFFF',
          border: '#E2E8F0',
        },
        clinical: {
          stable: {
            bg: '#E6F4EA',
            text: '#137333',
            border: '#A8DAB5',
          },
          review: {
            bg: '#FEF7E0',
            text: '#B06000',
            border: '#FCD34D',
          },
          critical: {
            bg: '#FCE8E6',
            text: '#C5221F',
            border: '#F87171',
          },
          info: {
            bg: '#E8F0FE',
            text: '#1A73E8',
            border: '#93C5FD',
          },
        },
      },
      fontFamily: {
        clinical: ['-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'Helvetica Neue', 'Arial', 'sans-serif'],
        mono: ['ui-monospace', 'SFMono-Regular', 'Menlo', 'Consolas', 'monospace'],
      },
    },
  },
  plugins: [],
}
