
import React from 'react';

export default function HistoryContainer({ children }: { children: React.ReactNode }) {
    return (
        <div
            className="bg-background-white backdrop-blur-xs rounded-t-md border-2 border-b-0 border-border-light flex flex-col overflow-hidden shadow-history"
            style={{
                width: '391px',
                height: '549px',
            }}
        >
            {/* Title - at relativeX:14, relativeY:25px */}
            <div className="px-[14px] pt-[25px] pb-2">
                <h3 className="text-title-md font-bold text-text-secondary font-bricolage">History</h3>
            </div>

            {/* Content Area */}
            <div className="flex-1 overflow-y-auto px-4 relative">
                {children}
            </div>
        </div>
    );
}
