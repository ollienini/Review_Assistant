'use client';

import { motion } from 'framer-motion';
import { usePathname } from 'next/navigation';

export default function Template({ children }: { children: React.ReactNode }) {
    const pathname = usePathname();
    const isSlideRightExit = pathname === '/page4' || pathname === '/page5' || pathname === '/page6';

    return (
        <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={isSlideRightExit ? { x: '100%', opacity: 1 } : { opacity: 0, y: -10 }}
            transition={{ ease: "easeInOut", duration: 0.3 }}
            className="w-full h-full"
        >
            {children}
        </motion.div>
    );
}
