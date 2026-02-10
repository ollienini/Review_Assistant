'use client';

import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { useRouter } from 'next/navigation';
import NavBar from '@/components/home/NavBar';
import HomeIndicator from '@/components/home/HomeIndicator';
import HistoryItem from '@/components/home/HistoryItem';

interface Project {
    id: number;
    title: string;
    created_at: string;
}

export default function HomeContent() {
    const router = useRouter();
    const [historyData, setHistoryData] = useState<Project[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetch('/api/projects?limit=100')
            .then(res => res.json())
            .then(data => {
                if (Array.isArray(data)) {
                    setHistoryData(data);
                }
                setLoading(false);
            })
            .catch(err => {
                console.error('Failed to fetch projects:', err);
                setLoading(false);
            });
    }, []);

    const formatDate = (dateString: string) => {
        try {
            const date = new Date(dateString);
            return `${date.getFullYear()}.${String(date.getMonth() + 1).padStart(2, '0')}.${String(date.getDate()).padStart(2, '0')}`;
        } catch (e) {
            return dateString;
        }
    };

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

            {/* History Section - White Card */}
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
                    overflow: 'hidden' // Ensure content stays within rounded corners
                }}
            >
                {/* History Title */}
                <div className="absolute" style={{ left: '24px', top: '24px', zIndex: 10 }}>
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

                {/* Content: Empty State or History List */}
                {!loading && historyData.length > 0 ? (
                    /* History Items List */
                    <motion.div
                        className="absolute flex flex-col scrollbar-hide"
                        style={{
                            left: '0',
                            top: '72px',
                            width: '100%',
                            maxHeight: '477px', // Adjusted to fit within card height
                            overflowY: 'auto',
                            overflowX: 'hidden',
                            paddingLeft: '8px',
                            paddingRight: '8px',
                            paddingBottom: '20px',
                            boxSizing: 'border-box',
                            scrollbarWidth: 'none',
                            msOverflowStyle: 'none'
                        }}
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        transition={{ delay: 0.2, duration: 0.5 }}
                    >
                        {historyData.map((item) => (
                            <HistoryItem
                                key={item.id}
                                title={item.title}
                                date={formatDate(item.created_at)}
                                onClick={() => router.push(`/page6?id=${item.id}`)} // Updated to pass ID if needed, though Page 6 logic likely needs param
                            />
                        ))}
                    </motion.div>
                ) : (
                    /* Empty State - Folder Icon + Try a review */
                    <div className="absolute flex flex-col items-center" style={{ left: '159px', top: '144px' }}>
                        {/* Folder Icon - 81x66 */}
                        <svg width="81" height="66" viewBox="0 0 81 66" fill="none" xmlns="http://www.w3.org/2000/svg">
                            <path d="M0 8C0 3.58172 3.58172 0 8 0H28L35 10H73C77.4183 10 81 13.5817 81 18V58C81 62.4183 77.4183 66 73 66H8C3.58172 66 0 62.4183 0 58V8Z" fill="url(#folder_bg)" />
                            <path d="M4 14C4 11.7909 5.79086 10 8 10H73C77.4183 10 81 13.5817 81 18V58C81 62.4183 77.4183 66 73 66H8C3.58172 66 0 62.4183 0 58V18C0 15.7909 1.79086 14 4 14Z" fill="url(#folder_front)" />
                            <defs>
                                <linearGradient id="folder_bg" x1="40.5" y1="0" x2="40.5" y2="66" gradientUnits="userSpaceOnUse">
                                    <stop stopColor="#B8DCFF" />
                                    <stop offset="1" stopColor="#8EC5FF" />
                                </linearGradient>
                                <linearGradient id="folder_front" x1="40.5" y1="10" x2="40.5" y2="66" gradientUnits="userSpaceOnUse">
                                    <stop stopColor="#D4EAFF" />
                                    <stop offset="1" stopColor="#A8D4FF" />
                                </linearGradient>
                            </defs>
                        </svg>

                        {/* Try a review text */}
                        <span
                            className="font-bricolage mt-4"
                            style={{
                                fontSize: '16px',
                                fontWeight: 400,
                                color: '#979797',
                                lineHeight: '39px'
                            }}
                        >
                            Try a review
                        </span>
                    </div>
                )}
            </div>

            {/* Hold to chat Button */}
            <motion.div
                className="absolute flex items-center justify-center cursor-pointer"
                style={{
                    left: '50%',
                    bottom: '60px',
                    width: '330px',
                    height: '59px',
                    borderRadius: '26px',
                    background: 'linear-gradient(135deg, rgba(225, 237, 255, 0.8) 0%, rgba(255, 255, 255, 0.8) 99%)',
                    border: '1px solid rgba(255, 255, 255, 0.8)',
                    boxShadow: '0 9px 61px rgba(173, 173, 173, 0.2), 0 0 0 4px rgba(255, 255, 255, 0.3)'
                }}
                initial={{ x: '-50%' }}
                onMouseDown={() => router.push('/page3')}
                onTouchStart={() => router.push('/page3')}
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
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
            </motion.div>

            {/* Home Indicator */}
            <HomeIndicator />
        </div >
    );
}
