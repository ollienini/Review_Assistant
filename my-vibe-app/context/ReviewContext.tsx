'use client';

import React, { createContext, useContext, useState, ReactNode } from 'react';

// Define message types
export type MessageRole = 'user' | 'assistant';

export interface SummaryData {
    id: number;
    summary: string;
}

export interface DeepThinkingData {
    thinking: string;
    questions: string[];
    selectedQuestion?: string; // Track which question was selected
    summaries?: SummaryData[]; // List of generated summaries
}

export interface Message {
    id: string;
    role: MessageRole;
    content: string; // User text or Assistant "Think" content (if deep mode)
    type?: 'text' | 'deep_thinking';
    data?: DeepThinkingData; // Extra data for deep thinking mode
    shouldStream?: boolean;
}

interface ReviewContextType {
    messages: Message[];
    setMessages: React.Dispatch<React.SetStateAction<Message[]>>;
    addMessage: (message: Message) => void;
    updateLastAssistantMessage: (updates: Partial<DeepThinkingData>) => void;
    isLoading: boolean;
    setIsLoading: (loading: boolean) => void;
    isRecording: boolean;
    setIsRecording: (recording: boolean) => void;
    clearHistory: () => void;
    markMessageAsStreamed: (id: string) => void;
}

const ReviewContext = createContext<ReviewContextType | undefined>(undefined);

export function ReviewProvider({ children }: { children: ReactNode }) {
    const [messages, setMessages] = useState<Message[]>([]);
    const [isLoading, setIsLoading] = useState(false);
    const [isRecording, setIsRecording] = useState(false);

    const addMessage = (message: Message) => {
        setMessages((prev) => [...prev, message]);
    };

    const updateLastAssistantMessage = (updates: Partial<DeepThinkingData>) => {
        setMessages((prev) => {
            const newMessages = [...prev];
            const lastMsgIndex = newMessages.findLastIndex(m => m.role === 'assistant');
            if (lastMsgIndex !== -1) {
                const lastMsg = newMessages[lastMsgIndex];
                if (lastMsg.data) {
                    newMessages[lastMsgIndex] = {
                        ...lastMsg,
                        data: { ...lastMsg.data, ...updates }
                    };
                }
            }
            return newMessages;
        });
    };

    const clearHistory = () => {
        console.log('ReviewContext: clearing history');
        setMessages([]);
    };

    const markMessageAsStreamed = (id: string) => {
        setMessages((prev) => prev.map(msg =>
            msg.id === id ? { ...msg, shouldStream: false } : msg
        ));
    };

    return (
        <ReviewContext.Provider value={{
            messages,
            setMessages,
            addMessage,
            updateLastAssistantMessage,
            isLoading,
            setIsLoading,
            isRecording,
            setIsRecording,
            clearHistory,
            markMessageAsStreamed
        }}>
            {children}
        </ReviewContext.Provider>
    );
}

export function useReview() {
    const context = useContext(ReviewContext);
    if (context === undefined) {
        throw new Error('useReview must be used within a ReviewProvider');
    }
    return context;
}
