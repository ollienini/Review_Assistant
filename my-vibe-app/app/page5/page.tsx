import HomeContent5 from "@/components/home/HomeContent5";

export default function Page5() {
    return (
        <div className="min-h-screen w-full flex items-center justify-center bg-gray-50">
            {/* Mobile Container - matches Page 6 */}
            <div
                className="relative overflow-hidden shadow-2xl"
                style={{
                    width: '429px',
                    height: '928px',
                    background: '#FFFFFF',
                }}
            >
                <HomeContent5 />
            </div>
        </div>
    );
}
