/** @type {import('tailwindcss').Config} */
export default {
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    theme: {
        extend: {
            colors: {
                charcoal: {
                    DEFAULT: '#1a1a1a',
                    light: '#2a2a2a',
                    dark: '#0f0f0f',
                },
                vellum: {
                    DEFAULT: '#f4f1ea',
                    dim: '#e8e4d8',
                    paper: '#fffdfa',
                },
                bronze: {
                    DEFAULT: '#8c6b3f',
                    light: '#b08d57',
                    dark: '#5e432a',
                },
            },
            fontFamily: {
                serif: ['"Cormorant Garamond"', 'serif'],
                sans: ['Inter', 'sans-serif'],
            },
            backgroundImage: {
                'vellum-texture': "url('/vellum-texture.png')", // We can generate this or use a gradient
            },
        },
    },
    plugins: [],
}
