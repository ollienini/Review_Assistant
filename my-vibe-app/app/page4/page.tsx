'use client';

import dynamic from 'next/dynamic';

const HomeContent4 = dynamic(() => import('@/components/home/HomeContent4'), { ssr: false });

export default function Page4() {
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
                <HomeContent4 />
            </div>
        </div>
    );
}
