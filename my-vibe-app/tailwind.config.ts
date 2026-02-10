import type { Config } from "tailwindcss";

const config: Config = {
    content: [
        "./pages/**/*.{js,ts,jsx,tsx,mdx}",
        "./components/**/*.{js,ts,jsx,tsx,mdx}",
        "./app/**/*.{js,ts,jsx,tsx,mdx}",
    ],
    theme: {
        extend: {
            colors: {
                // Solid Colors from DSL
                primary: {
                    DEFAULT: '#4A4B52',
                    dark: '#141519',
                    light: '#687286',
                },
                accent: {
                    blue: '#7FC0FB',
                    'blue-dark': '#4088F4',
                    'blue-light': '#B9DDFF',
                },
                background: {
                    gradient: '#C4D0FB',
                    white: 'rgba(255, 255, 255, 0.4)',
                    blur: 'rgba(255, 255, 255, 0.1)',
                    nav: 'rgba(255, 255, 255, 0.03)',
                },
                text: {
                    primary: '#4A4B52',
                    secondary: '#687286',
                    tertiary: 'rgba(23, 15, 73, 0.4)',
                    placeholder: '#979797',
                    dark: '#040404',
                    black: '#000000',
                    white: '#FFFFFF',
                },
                border: {
                    light: '#EFF4FC',
                    divider: 'rgba(0, 0, 0, 0.1)',
                },
            },
            backgroundImage: {
                // Main background gradient
                'home-gradient': 'conic-gradient(from 180deg at 50% 50%, rgba(247, 241, 229, 1) -17deg, rgba(219, 255, 246, 1) 65deg, rgba(216, 233, 255, 1) 154deg, rgba(255, 255, 255, 1) 257deg, rgba(247, 241, 229, 1) 343deg, rgba(219, 255, 246, 1) 425deg)',

                // History container border gradient
                'history-border': 'linear-gradient(136deg, rgba(255, 255, 255, 0.6) 1%, #EFF4FC 132%)',

                // Folder icon gradient
                'folder-icon': 'linear-gradient(130deg, #7FC0FB 25%, #4088F4 88%)',

                // Button gradients
                'button-main': 'linear-gradient(98deg, rgba(225, 237, 255, 0.49) 1%, rgba(255, 255, 255, 0.24) 97%)',
                'button-stroke': 'linear-gradient(284deg, rgba(176, 176, 176, 0) 6%, #FFFFFF 90%)',
                'button-blur-1': 'linear-gradient(94deg, rgba(219, 255, 246, 0.2) 1%, #D8E9FF 98%)',
            },
            fontFamily: {
                bricolage: ['var(--font-bricolage)', 'sans-serif'],
                sans: ['var(--font-geist-sans)', 'sans-serif'],
                mono: ['var(--font-geist-mono)', 'monospace'],
            },
            fontSize: {
                // Typography scale from DSL
                'title-lg': ['40px', { lineHeight: '48px', letterSpacing: '0' }],
                'title-md': ['24px', { lineHeight: '32px', letterSpacing: '0' }],
                'title-sm': ['22px', { lineHeight: '39px', letterSpacing: 'auto' }],
                'body-lg': ['18px', { lineHeight: '39px', letterSpacing: 'auto' }],
                'body-md': ['17px', { lineHeight: '20px', letterSpacing: 'auto' }],
                'body-sm': ['15px', { lineHeight: '18px', letterSpacing: '0' }],
            },
            fontWeight: {
                // Font weights from DSL
                medium: '500',
                semibold: '600',
                bold: '700',
            },
            borderRadius: {
                'xs': '3px',
                'sm': '13px',
                'md': '14px',
                'lg': '26px',
                'xl': '36px',
            },
            boxShadow: {
                'button': '0px 9px 61px 0px rgba(173, 173, 173, 0.2)',
                'history': 'inset 0 1px 0 0 rgba(255,255,255,0.6)',
            },
            backdropBlur: {
                'xs': '10.88px',
                'sm': '13.11px',
                'md': '25px',
                'lg': '27.2px',
                'xl': '35.36px',
            },
            blur: {
                'xs': '10.88px',
                'sm': '13.11px',
                'md': '25px',
                'lg': '27.2px',
                'xl': '35.36px',
            },
            spacing: {
                '4.5': '18px',
                '6.5': '26px',
            },
        },
    },
    plugins: [],
};

export default config;
