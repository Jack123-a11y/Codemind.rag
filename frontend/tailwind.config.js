/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'ui-sans-serif', 'system-ui', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'ui-monospace', 'SFMono-Regular', 'monospace'],
      },
      colors: {
        ink: {
          900: '#14161A',
          700: '#3A3D44',
          500: '#6B6F78',
          300: '#9CA0A8',
        },
        canvas: {
          DEFAULT: '#FAFAFA',
          surface: '#FFFFFF',
          sunken: '#F3F4F6',
        },
        line: {
          DEFAULT: '#E7E8EC',
          strong: '#D7D9DE',
        },
        accent: {
          DEFAULT: '#4F46E5',
          hover: '#4338CA',
          soft: '#EEF0FD',
        },
        signal: {
          DEFAULT: '#0D9488',
          soft: '#E6F5F3',
        },
      },
      boxShadow: {
        panel: '0 1px 2px rgba(20,22,26,0.04), 0 8px 24px rgba(20,22,26,0.06)',
      },
    },
  },
  plugins: [],
}
