/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // IBM Carbon Design System colors
        'carbon-bg': '#161616',
        'carbon-layer-01': '#262626',
        'carbon-layer-02': '#393939',
        'carbon-layer-03': '#525252',
        'carbon-field': '#393939',
        'carbon-border-subtle': '#393939',
        'carbon-border-strong': '#8d8d8d',
        'carbon-text-primary': '#f4f4f4',
        'carbon-text-secondary': '#c6c6c6',
        'carbon-text-placeholder': '#6f6f6f',
        'carbon-link': '#78a9ff',
        'carbon-interactive': '#0f62fe',
        'carbon-focus': '#0f62fe',
        'carbon-button-primary': '#0f62fe',
        'carbon-button-secondary': '#393939',
        'carbon-button-danger': '#da1e28',
        'carbon-support-error': '#ff8389',
        'carbon-support-success': '#42be65',
        'carbon-support-warning': '#f1c21b',
        'carbon-support-info': '#4589ff',
      },
      fontFamily: {
        'ibm-plex-sans': ['IBM Plex Sans', 'sans-serif'],
        'ibm-plex-mono': ['IBM Plex Mono', 'monospace'],
      },
      spacing: {
        'carbon-spacing-01': '0.125rem',
        'carbon-spacing-02': '0.25rem',
        'carbon-spacing-03': '0.5rem',
        'carbon-spacing-04': '0.75rem',
        'carbon-spacing-05': '1rem',
        'carbon-spacing-06': '1.5rem',
        'carbon-spacing-07': '2rem',
        'carbon-spacing-08': '2.5rem',
        'carbon-spacing-09': '3rem',
        'carbon-spacing-10': '4rem',
      },
      animation: {
        'carbon-fade-in': 'carbonFadeIn 0.11s cubic-bezier(0.2, 0, 0.38, 0.9)',
      },
      keyframes: {
        carbonFadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
      },
    },
  },
  plugins: [],
}

// Made with Bob
