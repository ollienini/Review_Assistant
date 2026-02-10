'use client';

import { useRouter } from 'next/navigation';
import NavBar from '@/components/home/NavBar';
import HistoryItem from '@/components/home/HistoryItem';
import HomeIndicator from '@/components/home/HomeIndicator';

// Mock history data
const historyData = [
    { id: 1, title: 'Statistics Math Quiz', date: '2026.02.02' },
    { id: 2, title: 'Statistics Math Quiz', date: '2026.02.01' },
    { id: 3, title: 'Statistics Math Quiz', date: '2026.01.28' },
    { id: 4, title: 'Statistics Math Quiz', date: '2026.01.20' },
    { id: 5, title: 'Statistics Math Quiz', date: '2026.01.15' },
];

export default function HomeContent2() {
    const router = useRouter();
    return (
        <div className="w-full h-full relative">
            {/* Nav Bar - 95px height at top */}
            <NavBar />

            {/* Start a new chat text - First line */}
            <div
                className="absolute"
                style={{ left: '32px', top: '120px', width: '380px', height: '48px' }}
            >
                <span
                    className="font-bricolage"
                    style={{
                        fontSize: '38px',
                        fontWeight: 600,
                        color: '#4A4B52',
                        lineHeight: '48px',
                        letterSpacing: '-0.64px'
                    }}
                >
                    Start a new chat
                </span>
            </div>

            {/* With + Logo - Second line */}
            <div className="absolute flex items-center gap-[8px]" style={{ left: '32px', top: '176px' }}>
                <span
                    className="font-bricolage"
                    style={{
                        fontSize: '38px',
                        fontWeight: 500,
                        color: '#4A4B52',
                        lineHeight: '48px',
                        letterSpacing: '-0.64px'
                    }}
                >
                    With
                </span>

                {/* Robot Logo - 42x42px */}
                <div
                    className="flex items-center justify-center"
                    style={{
                        width: '42px',
                        height: '42px'
                    }}
                >
                    <svg width="42" height="42" viewBox="0 0 42 42" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <circle cx="21" cy="21" r="21" fill="black" />
                        <rect x="11" y="14" width="20" height="14" rx="4" fill="white" />
                        <circle cx="16" cy="21" r="2.5" fill="black" />
                        <circle cx="26" cy="21" r="2.5" fill="black" />
                        <rect x="18" y="24" width="6" height="2" rx="1" fill="black" />
                        <rect x="17" y="9" width="8" height="5" rx="2" fill="white" />
                        <rect x="8" y="18" width="3" height="6" rx="1.5" fill="white" />
                        <rect x="31" y="18" width="3" height="6" rx="1.5" fill="white" />
                    </svg>
                </div>
            </div>

            {/* AI Review Assistant text - Third line */}
            <div
                className="absolute"
                style={{ left: '32px', top: '232px', width: '380px', height: '48px' }}
            >
                <span
                    className="font-bricolage"
                    style={{
                        fontSize: '38px',
                        fontWeight: 600,
                        color: 'rgba(23, 15, 73, 0.4)',
                        lineHeight: '48px',
                        letterSpacing: '-0.64px'
                    }}
                >
                    AI Review Assistant
                </span>
            </div>

            {/* History Section - White Card with Items */}
            <div
                className="absolute"
                style={{
                    left: '19px',
                    top: '290px',
                    width: '391px',
                    height: '549px',
                    background: 'linear-gradient(180deg, rgba(255, 255, 255, 0.5) 0%, rgba(255, 255, 255, 0.3) 80%, transparent 100%)',
                    borderRadius: '24px 24px 0 0',
                    boxShadow: '0 -4px 20px rgba(0, 0, 0, 0.03)',
                    overflow: 'hidden'
                }}
            >
                {/* History Title */}
                <div className="absolute" style={{ left: '24px', top: '24px' }}>
                    <span
                        className="font-bricolage"
                        style={{
                            fontSize: '22px',
                            fontWeight: 700,
                            color: '#687286',
                            lineHeight: '32px',
                            letterSpacing: '-0.12px'
                        }}
                    >
                        History
                    </span>
                </div>

                {/* History Items List */}
                <div
                    className="absolute flex flex-col scrollbar-hide"
                    style={{
                        left: '0',
                        top: '72px',
                        width: '100%',
                        maxHeight: '400px',
                        overflowY: 'auto',
                        overflowX: 'hidden',
                        paddingLeft: '8px',
                        paddingRight: '8px',
                        boxSizing: 'border-box',
                        scrollbarWidth: 'none',
                        msOverflowStyle: 'none'
                    }}
                >
                    {historyData.map((item) => (
                        <HistoryItem
                            key={item.id}
                            title={item.title}
                            date={item.date}
                            onClick={() => router.push('/page6')}
                        />
                    ))}
                </div>
            </div>

            {/* Hold to chat Button */}
            <div
                className="absolute flex items-center justify-center cursor-pointer"
                style={{
                    left: '50%',
                    bottom: '60px',
                    transform: 'translateX(-50%)',
                    width: '330px',
                    height: '59px',
                    borderRadius: '26px',
                    background: 'linear-gradient(135deg, rgba(225, 237, 255, 0.8) 0%, rgba(255, 255, 255, 0.8) 99%)',
                    border: '1px solid rgba(255, 255, 255, 0.8)',
                    boxShadow: '0 9px 61px rgba(173, 173, 173, 0.2), 0 0 0 4px rgba(255, 255, 255, 0.3)'
                }}
            >
                <span
                    className="font-bricolage"
                    style={{
                        fontSize: '22px',
                        fontWeight: 400,
                        color: '#141519',
                        lineHeight: '39px'
                    }}
                >
                    Hold to chat
                </span>
            </div>

            {/* Home Indicator */}
            <HomeIndicator />
        </div>
    );
}
