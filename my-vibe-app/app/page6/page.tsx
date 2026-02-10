'use client';

import dynamic from 'next/dynamic';

const HomeContent6 = dynamic(() => import('@/components/home/HomeContent6'), { ssr: false });

export default function Page6() {
    return (
        <div className="min-h-screen w-full flex items-center justify-center bg-gray-50">
            {/* Mobile Container - matches SVG viewport */}
            <div
                className="relative overflow-hidden shadow-2xl"
                style={{
                    width: '429px',
                    height: '928px',
                    background: '#FFFFFF',
                }}
            >
                <HomeContent6 />
            </div>
        </div>
    );
}
