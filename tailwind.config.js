/** @type {import('tailwindcss').Config} */
/* Locked Electric Design System Tokens — Sunfish Boat Rides Naivasha (PRD v2.0 §3) */
module.exports = {
  content: ['./templates/**/*.html', './apps/**/*.py'],
  theme: {
    extend: {
      colors: {
        obsidian: '#131218',
        ultraviolet: '#6750E8',
        'acid-lime': '#C8F04A',
        'ice-lavender': '#EEF1FF',
        'muted-ink': '#515266',
        border: '#DDE1EB',
        'accessible-violet': '#5138C9',
        success: '#16734B',
        warning: '#945700',
        danger: '#B42318',
      },
      fontFamily: {
        display: ['"Bricolage Grotesque"', 'system-ui', '-apple-system', 'sans-serif'],
        sans: ['"IBM Plex Sans"', 'system-ui', '-apple-system', 'sans-serif'],
      },
      maxWidth: {
        site: '1360px',
      },
      borderRadius: {
        card: '16px',
        pill: '9999px',
      },
    },
  },
  plugins: [],
};
