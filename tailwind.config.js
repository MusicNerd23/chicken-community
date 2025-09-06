/** Tailwind config for Chicken Community (M1)
 * - Dark mode: class-based (toggle via JS)
 * - Theme colors: orange, teal, white (default bg white)
 */
module.exports = {
  darkMode: 'class',
  content: [
    './templates/**/*.html',
    './app/**/*.py',
    './static/js/**/*.js'
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: [
          'Inter var',
          'Inter',
          'ui-sans-serif',
          'system-ui',
          '-apple-system',
          'Segoe UI',
          'Roboto',
          'Helvetica Neue',
          'Arial',
          'Noto Sans',
          'sans-serif'
        ],
      },
      colors: {
        brand: {
          orange: {
            DEFAULT: '#ea580c', // orange-600
            light: '#f97316',   // orange-500
            dark: '#c2410c',    // orange-700
          },
          teal: {
            DEFAULT: '#0f766e', // teal-700
            light: '#14b8a6',   // teal-500
            dark: '#115e59',    // teal-800
          },
        },
      },
      keyframes: {
        fadeIn: {
          '0%': { opacity: 0, transform: 'translateY(8px)' },
          '100%': { opacity: 1, transform: 'translateY(0)' },
        },
        pop: {
          '0%': { transform: 'scale(0.97)' },
          '100%': { transform: 'scale(1)' },
        },
      },
      animation: {
        'fade-in': 'fadeIn 400ms ease-out both',
        'pop': 'pop 120ms ease-out both',
      },
    },
  },
  plugins: [],
};
