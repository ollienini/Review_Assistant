import React from 'react';

export default function NavBar() {
    return (
        <div
            className="absolute top-0 left-0 right-0 z-50"
            style={{
                height: '95px',
                background: 'rgba(255, 255, 255, 0.03)',
                backdropFilter: 'blur(13.6px)',
                WebkitBackdropFilter: 'blur(13.6px)',
            }}
        >
            {/* Status Bar indicators at y:11 */}
            <div className="absolute flex justify-center items-center" style={{ left: '17px', top: '9.33px', width: '54px', height: '18px' }}>
                <span
                    className="font-bricolage"
                    style={{
                        fontSize: '15px',
                        fontWeight: 600,
                        color: '#000000',
                        lineHeight: '18px',
                        letterSpacing: '-0.5px'
                    }}
                >
                    9:41
                </span>
            </div>

            {/* Right side icons - Cellular, WiFi, Battery */}
            <div className="absolute flex items-center gap-[6px] z-50" style={{ left: '340px', top: '12px' }}>
                {/* Cellular */}
                <img
                    src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTciIGhlaWdodD0iMTEiIHZpZXdCb3g9IjAgMCAxNyAxMSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB4PSIxIiB5PSI2IiB3aWR0aD0iMyIgaGVpZ2h0PSI1IiByeD0iMSIgZmlsbD0iYmxhY2siLz48cmVjdCB4PSI1LjUiIHk9IjQiIHdpZHRoPSIzIiBoZWlnaHQ9IjciIHJ4PSIxIiBmaWxsPSJibGFjayIvPjxyZWN0IHg9IjEwIiB5PSIyIiB3aWR0aD0iMyIgaGVpZ2h0PSI5IiByeD0iMSIgZmlsbD0iYmxhY2siLz48cmVjdCB4PSIxNC41IiB5PSIwIiB3aWR0aD0iMyIgaGVpZ2h0PSIxMSIgcnk9IjEiIGZpbGw9ImJsYWNrIi8+PC9zdmc+"
                    alt="Cellular"
                    width="17"
                    height="11"
                />

                {/* WiFi */}
                <img
                    src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTYiIGhlaWdodD0iMTEiIHZpZXdCb3g9IjAgMCAxNiAxMSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cGF0aCBmaWxsLXJ1bGU9ImV2ZW5vZGQiIGNsaXAtcnVsZT0iZXZlbm9kZCIgZD0iTTE1LjMzIDMuNUMxNS4zMyAzLjUgMTIuMzMgMC41IDggMC41QzMuNjcgMC41IDAuNjcgMy41IDAuNjcgMy41TDggMTFMMTUuMzMgMy41Wk0yLjU0IDUuNDFMOCAxMC45OUwxMy40NiA1LjQxQzEzLjQ2IDUuNDEgMTEuNDUgMy4xNyA4IDMuMTdDNC41NSAzLjE3IDIuNTQgNS40MSAyLjU0IDUuNDFaIiBmaWxsPSJibGFjayIvPjxwYXRoIGQ9Ik04IDExTDE1LjMzIDMuNUMxNS4zMyAzLjUgMTIuMzMgMC41IDggMC41QzMuNjcgMC41IDAuNjcgMy41IDAuNjcgMy41TDggMTFaIiBmaWxsPSJibGFjayIvPjwvc3ZnPg=="
                    alt="WiFi"
                    width="16"
                    height="11"
                />

                {/* Battery - Inline SVG */}
                <svg width="25" height="12" viewBox="0 0 25 12" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <rect x="1" y="1" width="20" height="10" rx="2" stroke="black" strokeWidth="1" fill="none" />
                    <rect x="3" y="3" width="16" height="6" rx="1" fill="black" />
                    <rect x="22" y="4" width="2" height="4" rx="0.5" fill="black" />
                </svg>
            </div>

            {/* Hamburger Menu Button - 24x24, positioned below status icons on right */}
            <div
                className="absolute flex items-center justify-center cursor-pointer z-50"
                style={{
                    left: '373px',
                    top: '56px',
                    width: '24px',
                    height: '24px',
                    display: 'none' // Hidden as per user request
                }}
            >
                <svg width="18" height="12" viewBox="0 0 18 12" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M1 1H17" stroke="black" strokeWidth="2" strokeLinecap="round" />
                    <path d="M1 6H17" stroke="black" strokeWidth="2" strokeLinecap="round" />
                    <path d="M1 11H17" stroke="black" strokeWidth="2" strokeLinecap="round" />
                </svg>
            </div>
        </div>
    );
}
