import React, { useState, useEffect } from 'react';

interface TypewriterProps {
    text: string;
    speed?: number;
    initialDelay?: number;
    onComplete?: () => void;
}

export const Typewriter: React.FC<TypewriterProps> = ({
    text,
    speed = 30,
    initialDelay = 0,
    onComplete
}) => {
    const [displayedText, setDisplayedText] = useState('');
    const [currentIndex, setCurrentIndex] = useState(0);
    const [isStarted, setIsStarted] = useState(false);

    useEffect(() => {
        // Reset state when text changes
        setDisplayedText('');
        setCurrentIndex(0);
        setIsStarted(false);
    }, [text]);

    useEffect(() => {
        if (!isStarted) {
            const startTimer = setTimeout(() => {
                setIsStarted(true);
            }, initialDelay);
            return () => clearTimeout(startTimer);
        }

        if (currentIndex < text.length) {
            const timeout = setTimeout(() => {
                setDisplayedText(prev => prev + text.charAt(currentIndex));
                setCurrentIndex(prev => prev + 1);
            }, speed);

            return () => clearTimeout(timeout);
        } else {
            if (onComplete) {
                onComplete();
            }
        }
    }, [currentIndex, isStarted, text, speed, initialDelay, onComplete]);

    return <>{displayedText}</>;
};
