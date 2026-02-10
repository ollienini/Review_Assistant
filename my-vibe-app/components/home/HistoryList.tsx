
import React from 'react';
import { BarChart3 } from 'lucide-react';

interface QuizItemProps {
    title: string;
    date: string;
    count: number;
}

const QuizItem = ({ title, date, count }: QuizItemProps) => (
    <div className="w-full bg-white/40 border border-white/24 backdrop-blur-md rounded-[20px] p-4 flex items-center gap-4 mb-4 shadow-sm">
        <div className="w-[54px] h-[66px] bg-[#C4D0FB] rounded-lg flex items-center justify-center relative overflow-hidden flex-shrink-0">
            {/* Decorative inner shape mimicking the icon background */}
            <div className="absolute top-0 left-0 w-full h-full bg-gradient-to-br from-white/40 to-transparent" />
            <BarChart3 className="w-8 h-8 text-[#6A5AE0] relative z-10 fill-[#6A5AE0] bg-white rounded p-1" />
        </div>
        <div className="flex flex-col gap-1 flex-1">
            <h3 className="text-[16px] font-medium text-[#040404] leading-tight">{title}</h3>
            <p className="text-[12px] text-[#858494]">{date}</p>
        </div>
        <div className="ml-auto text-[#C4C4C4]">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M9 18L15 12L9 6" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
        </div>
    </div>
);

export default function HistoryList() {
    const historyData = [
        { title: 'Statistics Math Quiz', date: '2026.02.02', count: 12 },
        { title: 'Statistics Math Quiz', date: '2026.02.01', count: 12 },
        { title: 'Statistics Math Quiz', date: '2026.01.28', count: 12 },
        { title: 'Statistics Math Quiz', date: '2026.01.20', count: 12 },
        { title: 'Statistics Math Quiz', date: '2026.01.15', count: 12 },
    ];

    return (
        <div className="px-6 py-4 flex flex-col w-full">
            <h3 className="text-[24px] font-bold text-[#687286] mb-4">History</h3>
            <div className="flex flex-col pb-24">
                {historyData.map((item, index) => (
                    <QuizItem key={index} {...item} />
                ))}
            </div>
        </div>
    );
}
