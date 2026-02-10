'use client';

interface HomeIndicatorProps {
    color?: string;
    zIndex?: number;
}

export default function HomeIndicator({ color = '#FFFFFF', zIndex = 20 }: HomeIndicatorProps) {
    return (
        <div
            className="absolute"
            style={{
                left: '50%',
                bottom: '20px',
                transform: 'translateX(-50%)',
                width: '145px',
                height: '6px',
                borderRadius: '3px',
                background: color,
                zIndex: zIndex
            }}
        />
    );
}
