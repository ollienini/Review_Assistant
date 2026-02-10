
import React from 'react';

export default function HomeHeader() {
    return (
        <div className="w-full h-full flex flex-col gap-1 pt-4">
            {/* "Start a new chat" - 40px/48px */}
            <h1 className="text-title-lg font-semibold text-text-primary font-bricolage">
                Start a new chat
            </h1>

            {/* "With" + Logo */}
            <div className="flex items-center gap-3">
                <span className="text-title-lg font-medium text-text-primary font-bricolage">With</span>
                <div className="w-[42px] h-[42px] rounded-xl overflow-hidden">
                    <img
                        src="https://image-resource.mastergo.com/124853438539938/124853438539939/eaff63f3fab931797b29089cb116e29e.png"
                        alt="Logo"
                        className="w-full h-full object-cover"
                    />
                </div>
            </div>

            {/* "AI Review Assistant" */}
            <h2 className="text-title-lg font-semibold text-text-tertiary font-bricolage">
                AI Review Assistant
            </h2>
        </div>
    );
}
