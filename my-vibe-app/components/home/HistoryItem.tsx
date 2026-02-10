'use client';

interface HistoryItemProps {
    title: string;
    date: string;
    tag?: string;
    onClick?: () => void;
}

export default function HistoryItem({ title, date, tag, onClick }: HistoryItemProps) {
    return (
        <div
            className="flex items-center cursor-pointer relative"
            style={{
                width: '93%',
                height: '84px',
                padding: '16px',
                border: '1px solid rgba(255, 255, 255, 0.8)',
                borderRadius: '16px',
                marginBottom: '8px',
                background: 'rgba(255, 255, 255, 0.3)'
            }}
            onClick={onClick}
        >
            {/* Icon - User's Frame.svg */}
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" width="70.26" height="67.22" viewBox="0 0 70.26300048828125 67.223876953125" style={{ flexShrink: 0 }}>
                <defs>
                    <clipPath id="master_svg0_2_0162_2_0041">
                        <rect x="0" y="0" width="70.26300048828125" height="67.223876953125" rx="20" />
                    </clipPath>
                </defs>
                <g clipPath="url(#master_svg0_2_0162_2_0041)">
                    <rect x="0" y="0" width="70.26300048828125" height="67.223876953125" rx="20" fill="#C4D0FB" fillOpacity="1" />
                    <path d="M16 24C16 19.581722001353654 19.581722001353654 16 24 16L70 16C70 16 70 16 70 16L70 74C70 78.41827799864635 66.41827799864635 82 62 82L24 82C19.581722001353654 82 16 78.41827799864635 16 74Z" fill="#FFFFFF" fillOpacity="1" />
                    <rect x="25" y="40" width="6" height="32" rx="3" fill="#6A5AE0" fillOpacity="1" />
                    <rect x="37" y="36" width="6" height="47" rx="3" fill="#C4D0FB" fillOpacity="1" />
                    <rect x="49" y="32" width="6" height="41" rx="3" fill="#6A5AE0" fillOpacity="1" />
                </g>
            </svg>

            {/* Text content */}
            <div className="flex flex-col flex-1" style={{ marginLeft: '29px', marginRight: '10px' }}>
                <span
                    style={{
                        fontFamily: 'var(--font-rubik), Rubik, sans-serif',
                        fontSize: '16px',
                        fontWeight: 500,
                        color: '#040404',
                        lineHeight: '24px'
                    }}
                >
                    {title}
                </span>
                <span
                    className="font-bricolage"
                    style={{
                        fontSize: '14px',
                        fontWeight: 400,
                        color: '#8E8E93',
                        lineHeight: '20px',
                        marginTop: '2px'
                    }}
                >
                    {date}
                </span>
                {tag && (
                    <span
                        className="font-bricolage absolute"
                        style={{
                            left: '68px',
                            bottom: '8px',
                            fontSize: '12px',
                            fontWeight: 500,
                            color: '#8B7FC7',
                            lineHeight: '16px'
                        }}
                    >
                        ◇ {tag}
                    </span>
                )}
            </div>

            {/* Chevron arrow */}
            <svg width="8" height="14" viewBox="0 0 8 14" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M1 1L7 7L1 13" stroke="#C7C7CC" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
        </div>
    );
}
