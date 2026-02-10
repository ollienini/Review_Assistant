
import React from 'react';

export default function BottomControls() {
    return (
        <div className="w-full flex flex-col items-center pb-9 pt-4">
            {/* Hold to Chat Button - 330×59px */}
            <div className="relative flex items-center justify-center" style={{ width: '330px', height: '59px' }}>
                {/* Blur layers */}
                <div
                    className="absolute blur-xl rounded-sm opacity-65"
                    style={{
                        width: '298px',
                        height: '30px',
                        top: '29px',
                        left: '16px',
                        background: 'linear-gradient(94deg, rgba(219, 255, 246, 0.2) 1%, #D8E9FF 98%)',
                    }}
                />
                <div
                    className="absolute blur-xs rounded-sm opacity-20"
                    style={{
                        width: '298px',
                        height: '34px',
                        top: '25px',
                        left: '16px',
                        background: 'rgba(219, 255, 246, 0.2)',
                    }}
                />

                {/* Main Button */}
                <div
                    className="absolute inset-0 rounded-lg backdrop-blur-md flex items-center justify-center bg-button-main shadow-button border border-white/40"
                >
                    <span className="text-title-sm font-normal text-primary-dark font-bricolage">Hold to chat</span>
                </div>
            </div>

            {/* Home Indicator - 145×6px */}
            <div className="mt-[19px] w-[145px] h-[6px] bg-white rounded-xs"></div>
        </div>
    );
}
