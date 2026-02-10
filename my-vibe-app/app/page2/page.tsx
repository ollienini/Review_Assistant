'use client';

import dynamic from 'next/dynamic';

const HomeContent2 = dynamic(() => import('@/components/home/HomeContent2'), { ssr: false });

export default function Page2() {
    return (
        <div className="min-h-screen w-full flex items-center justify-center bg-gray-50">
            {/* Mobile Container - matches SVG viewport */}
            <div
                className="relative overflow-hidden shadow-2xl"
                style={{
                    width: '429px',
                    height: '928px',
                    background: 'linear-gradient(135deg, #D8E9FF 0%, rgba(219, 255, 246, 0.2) 100%)',
                }}
            >
                <HomeContent2 />
            </div>
        </div>
    );
}
