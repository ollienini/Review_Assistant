'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import NavBar from '@/components/home/NavBar';
import HomeIndicator from '@/components/home/HomeIndicator';
import HistoryItem from '@/components/home/HistoryItem';

// Mock history data
const historyData = [
    { id: 1, title: 'Statistics Math Quiz', date: '2026.02.02' },
    { id: 2, title: 'Statistics Math Quiz', date: '2026.02.01' },
    { id: 3, title: 'Statistics Math Quiz', date: '2026.01.28' },
    { id: 4, title: 'Statistics Math Quiz', date: '2026.01.20' },
    { id: 5, title: 'Statistics Math Quiz', date: '2026.01.15' },
];

export default function HomeContent3() {
    const router = useRouter();
    const [startX, setStartX] = useState<number | null>(null);

    // Gesture Handling
    const handleStart = (clientX: number) => {
        setStartX(clientX);
    };

    const handleEnd = (clientX: number) => {
        if (startX === null) return;

        const diff = clientX - startX;
        const threshold = 50; // Minimum swipe distance

        if (Math.abs(diff) < threshold) {
            // Tap / Click / Release without swipe -> Go back to Home
            router.push('/');
        } else if (diff > threshold) {
            // Swipe Right -> Page 5 (Deep Thinking)
            router.push('/page5');
        } else if (diff < -threshold) {
            // Swipe Left -> Page 4 (Self Talking)
            router.push('/page4');
        }

        setStartX(null);
    };

    return (
        <div
            className="w-full h-full relative"
            onMouseDown={(e) => handleStart(e.clientX)}
            onMouseUp={(e) => handleEnd(e.clientX)}
            onTouchStart={(e) => handleStart(e.touches[0].clientX)}
            onTouchEnd={(e) => handleEnd(e.changedTouches[0].clientX)}
        >
            {/* Background Content (Sharp) */}
            <div
                className="absolute inset-0"
            >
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
                            />
                        ))}
                    </div>
                </div>
            </div>

            {/* Overlay Layer - Semi-transparent with backdrop blur */}
            <div
                className="absolute"
                style={{
                    width: '427px',
                    top: '95px',
                    bottom: '0',
                    left: '50%',
                    transform: 'translateX(calc(-50% + 1.5px))',
                    background: 'rgba(255, 255, 255, 0.1)',
                    backdropFilter: 'blur(10px)',
                    WebkitBackdropFilter: 'blur(10px)',
                    zIndex: 10
                }}
            />

            {/* Clear NavBar on top */}
            <div className="absolute top-0 left-0 right-0">
                <NavBar />
            </div>

            {/* Mode Selection Buttons */}
            <div
                className="absolute flex items-center justify-center"
                style={{
                    left: '50%',
                    bottom: '120px',
                    transform: 'translateX(-50%)',
                    gap: '26px',
                    zIndex: 20
                }}
            >
                {/* Self-talking Button - Swipe Left Target / Page 4 */}
                <div
                    className="flex items-center justify-center cursor-pointer"
                    style={{
                        width: '183px',
                        height: '49px',
                        borderRadius: '26px',
                        background: 'rgba(138, 174, 255, 0.1)',
                        border: '1px solid #FFFFFF',
                        boxSizing: 'border-box'
                    }}
                    onClick={(e) => { e.stopPropagation(); router.push('/page4'); }}
                >
                    <span
                        className="font-bricolage"
                        style={{
                            fontSize: '18px',
                            fontWeight: 200,
                            color: '#141519',
                            lineHeight: '39px'
                        }}
                    >
                        self-talking
                    </span>
                </div>

                {/* Deep-thinking Button - Swipe Right Target / Page 5 */}
                <div
                    className="flex items-center justify-center cursor-pointer"
                    style={{
                        width: '183px',
                        height: '50px',
                        borderRadius: '26px',
                        background: 'rgba(138, 174, 255, 0.1)',
                        border: '1px solid #FFFFFF',
                        boxSizing: 'border-box'
                    }}
                    onClick={(e) => { e.stopPropagation(); router.push('/page5'); }}
                >
                    <span
                        className="font-bricolage"
                        style={{
                            fontSize: '18px',
                            fontWeight: 200,
                            color: '#141519',
                            lineHeight: '39px'
                        }}
                    >
                        deep-thinking
                    </span>
                </div>
            </div>

            {/* Release to cancel text */}
            <div
                className="absolute flex items-center justify-center"
                style={{
                    left: '50%',
                    bottom: '60px',
                    transform: 'translateX(-50%)',
                    zIndex: 20
                }}
            >
                <span
                    className="font-bricolage"
                    style={{
                        fontSize: '20px',
                        fontWeight: 400,
                        color: '#979797',
                        lineHeight: '39px'
                    }}
                >
                    release to cancel
                </span>
            </div>

            {/* Home Indicator */}
            <HomeIndicator />
        </div>
    );
}
