'use client';

import React, { useRef, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { ChevronLeft, Copy, ArrowUpRight, Mic, Image, SendHorizonal, SquarePen, Send } from "lucide-react";
import HomeIndicator from "@/components/home/HomeIndicator";
import Link from "next/link";
import { useReview, Message, SummaryData } from "@/context/ReviewContext";
import { Typewriter } from "@/components/ui/Typewriter";


export default function HomeContent5() {
    const {
        messages,
        addMessage,
        updateLastAssistantMessage,
        isLoading,
        setIsLoading,
        isRecording,
        setIsRecording,
        setMessages,
        clearHistory,
        markMessageAsStreamed
    } = useReview();

    const [inputValue, setInputValue] = React.useState('');
    const [editingSummaryId, setEditingSummaryId] = React.useState<number | null>(null);
    const [editingContent, setEditingContent] = React.useState('');
    const hasGeneratedSummaryRef = useRef(false);
    const messagesEndRef = useRef<HTMLDivElement>(null);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages, isLoading, editingSummaryId]);

    // Cleanup history on unmount ONLY if a summary was generated
    useEffect(() => {
        return () => {
            if (hasGeneratedSummaryRef.current) {
                // We need to clear the history in the context
                // Since we can't easily call the hook function inside the cleanup of a component that might be unmounting
                // We will rely on the fact that the context provider is stable.
                // However, accessing the 'clearHistory' from the closure might be stale.
                // But 'clearHistory' from useReview should be stable if defined correctly.
                // Let's assume we can call it.
                // Note: The clearAction must be defined outside or captured.
            }
        };
    }, []);

    // We need to capture clearHistory in a ref to call it in cleanup
    const clearHistoryRef = useRef(clearHistory);
    useEffect(() => {
        clearHistoryRef.current = clearHistory;
    }, [clearHistory]);

    useEffect(() => {
        return () => {
            console.log('HomeContent5 cleanup: Unmounting, hasGeneratedSummary:', hasGeneratedSummaryRef.current);
            if (hasGeneratedSummaryRef.current) {
                console.log('HomeContent5 cleanup: Calling clearHistory');
                clearHistoryRef.current();
            }
        };
    }, []);

    const handleCopy = async (content: string) => {
        try {
            await navigator.clipboard.writeText(content);
        } catch (err) {
            console.error('Failed to copy text: ', err);
        }
    };

    const handleRecordStart = async () => {
        setIsRecording(true);
        try {
            await fetch('/api/voice/start', { method: 'POST' });
        } catch (error) {
            console.error('Error starting recording:', error);
            setIsRecording(false);
        }
    };

    const handleRecordStop = async () => {
        setIsRecording(false);
        try {
            const response = await fetch('/api/voice/stop', { method: 'POST' });
            const data = await response.json();
            if (data.status === 'success' && data.text) {
                setInputValue((prev) => {
                    const newText = prev ? `${prev} ${data.text}` : data.text;
                    return newText;
                });
            }
        } catch (error) {
            console.error('Error stopping recording:', error);
        }
    };

    const handleSend = async (content: string) => {
        if (!content.trim()) return;

        // Dismiss suggestions from the previous turn if they exist
        updateLastAssistantMessage({ questions: [] });


        const userMsg: Message = {
            id: crypto.randomUUID(),
            role: 'user',
            content: content,
            type: 'text'
        };
        addMessage(userMsg);
        setInputValue('');
        setIsLoading(true);

        try {
            const isFirstTurn = messages.length === 0;
            const endpoint = isFirstTurn ? '/api/process' : '/api/chat';
            const body = isFirstTurn
                ? { text: content, mode: 'deep' }
                : { content: content };

            const response = await fetch(endpoint, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(body)
            });

            if (!response.ok) throw new Error('API call failed');
            const data = await response.json();

            // Construct assistant message
            const assistantMsg: Message = {
                id: crypto.randomUUID(),
                role: 'assistant',
                content: 'Deep Thinking Response',
                type: 'deep_thinking',
                data: {
                    thinking: data.thinking || '',
                    questions: data.questions || []
                },
                shouldStream: true
            };
            addMessage(assistantMsg);

        } catch (error) {
            console.error('Error in chat:', error);
            // Handle error state if needed
        } finally {
            setIsLoading(false);
        }
    };

    const handleSuggestionClick = async (question: string) => {
        // 1. Update previous assistant message to show selected question and hide buttons
        updateLastAssistantMessage({ selectedQuestion: question });

        // Removed automatic handleSend(question) per user request.
        // The user will now type their answer manually.
    };

    const handleSummary = async () => {
        // Mark that we have generated (or are generating) a summary, so cleanup will happen on exit
        hasGeneratedSummaryRef.current = true;

        // 1. Hide buttons
        updateLastAssistantMessage({ questions: [] });

        setIsLoading(true);
        try {
            const response = await fetch('/api/summary', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ mode: 'deep' }) // Payload might need adjustment based on backend
            });

            if (!response.ok) throw new Error('Summary generation failed');
            const data = await response.json();

            // The backend returns { summaries: [{ project_id, summary, ... }] }
            // We map this to our SummaryData structure
            const summaries: SummaryData[] = data.summaries.map((s: any) => ({
                id: s.project_id,
                summary: s.summary
            }));

            // Create a new assistant message for the summary
            const summaryMsg: Message = {
                id: crypto.randomUUID(),
                role: 'assistant',
                content: 'Here is the summary of our conversation:',
                type: 'deep_thinking',
                data: {
                    thinking: '',
                    questions: [],
                    summaries: summaries
                },
                shouldStream: true
            };
            addMessage(summaryMsg);

        } catch (error) {
            console.error('Error generating summary:', error);
            // If error, maybe we shouldn't clear? But user wanted "After clicking..."
            // So we keep the ref as true.
        } finally {
            setIsLoading(false);
        }
    };

    const handleEditSummary = (id: number, content: string) => {
        setEditingSummaryId(id);
        setEditingContent(content);
    };

    const handleSaveSummary = async (id: number) => {
        setIsLoading(true);
        try {
            const response = await fetch(`/api/projects/${id}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ summary: editingContent })
            });

            if (!response.ok) throw new Error('Failed to update summary');

            // Update UI
            setMessages(prev => prev.map(msg => {
                if (msg.role === 'assistant' && msg.data?.summaries) {
                    const updatedSummaries = msg.data.summaries.map(s =>
                        s.id === id ? { ...s, summary: editingContent } : s
                    );
                    return {
                        ...msg,
                        data: {
                            ...msg.data,
                            summaries: updatedSummaries
                        }
                    };
                }
                return msg;
            }));

        } catch (error) {
            console.error('Error saving summary:', error);
        } finally {
            setIsLoading(false);
            setEditingSummaryId(null);
        }
    };

    return (
        <div
            className="w-full h-full relative flex flex-col overflow-hidden"
            style={{
                background: "linear-gradient(180deg, rgba(234, 243, 253, 0.95) 0%, rgba(247, 241, 229, 0.6) 100%)",
            }}
        >

            {/* Header / Nav Bar */}
            <div
                className="relative overflow-hidden flex-shrink-0"
                style={{
                    width: '100%',
                    height: 95,
                    background: "#D8E9FF",
                    borderBottom: "0.5px solid rgba(0, 0, 0, 0.1)",
                    zIndex: 20,
                }}
            >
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

                {/* Right side icons */}
                <div className="absolute flex items-center gap-[6px] z-50" style={{ left: '340px', top: '12px' }}>
                    <img
                        src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTciIGhlaWdodD0iMTEiIHZpZXdCb3g9IjAgMCAxNyAxMSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB4PSIxIiB5PSI2IiB3aWR0aD0iMyIgaGVpZ2h0PSI1IiByeD0iMSIgZmlsbD0iYmxhY2siLz48cmVjdCB4PSI1LjUiIHk9IjQiIHdpZHRoPSIzIiBoZWlnaHQ9IjciIHJ4PSIxIiBmaWxsPSJibGFjayIvPjxyZWN0IHg9IjEwIiB5PSIyIiB3aWR0aD0iMyIgaGVpZ2h0PSI5IiByeD0iMSIgZmlsbD0iYmxhY2siLz48cmVjdCB4PSIxNC41IiB5PSIwIiB3aWR0aD0iMyIgaGVpZ2h0PSIxMSIgcnk9IjEiIGZpbGw9ImJsYWNrIi8+PC9zdmc+"
                        alt="Cellular"
                        width="17"
                        height="11"
                    />
                    <img
                        src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTYiIGhlaWdodD0iMTEiIHZpZXdCb3g9IjAgMCAxNiAxMSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cGF0aCBmaWxsLXJ1bGU9ImV2ZW5vZGQiIGNsaXAtcnVsZT0iZXZlbm9kZCIgZD0iTTE1LjMzIDMuNUMxNS4zMyAzLjUgMTIuMzMgMC41IDggMC41QzMuNjcgMC41IDAuNjcgMy41IDAuNjcgMy41TDggMTFMMTUuMzMgMy41Wk0yLjU0IDUuNDFMOCAxMC45OUwxMy40NiA1LjQxQzEzLjQ2IDUuNDEgMTEuNDUgMy4xNyA4IDMuMTdDNC41NSAzLjE3IDIuNTQgNS40MSAyLjU0IDUuNDFaIiBmaWxsPSJibGFjayIvPjxwYXRoIGQ9Ik04IDExTDE1LjMzIDMuNUMxNS4zMyAzLjUgMTIuMzMgMC41IDggMC41QzMuNjcgMC41IDAuNjcgMy41IDAuNjcgMy41TDggMTFaIiBmaWxsPSJibGFjayIvPjwvc3ZnPg=="
                        alt="WiFi"
                        width="16"
                        height="11"
                    />
                    <svg width="25" height="12" viewBox="0 0 25 12" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <rect x="1" y="1" width="20" height="10" rx="2" stroke="black" strokeWidth="1" fill="none" />
                        <rect x="3" y="3" width="16" height="6" rx="1" fill="black" />
                        <rect x="22" y="4" width="2" height="4" rx="0.5" fill="black" />
                    </svg>
                </div>

                <nav className="relative h-full w-full">
                    <Link
                        href="/"
                        className="absolute flex items-center justify-center"
                        style={{
                            left: '20px',
                            top: '53px',
                            width: '20px',
                            height: '20px',
                            color: '#000000'
                        }}
                    >
                        <ChevronLeft className="w-6 h-6" style={{ strokeWidth: '2.5px' }} />
                    </Link>

                    <span
                        className="absolute left-1/2 -translate-x-1/2 text-[#000000]"
                        style={{
                            top: '53px',
                            height: '20px',
                            fontFamily: "'Alibaba PuHuiTi 2.0', sans-serif",
                            fontSize: '17px',
                            fontWeight: 400,
                            lineHeight: '20px',
                            textAlign: 'center',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            whiteSpace: 'nowrap'
                        }}
                    >
                        deep thinking
                    </span>
                </nav>
            </div>

            {/* Content Area */}
            <div className="relative flex-1 min-h-0 flex flex-col overflow-hidden">
                {/* Semi-transparent Overlay Card */}
                <div
                    className="absolute inset-x-0 rounded-t-[20px] pointer-events-none"
                    style={{
                        top: 0,
                        bottom: 0,
                        background: "rgba(255, 255, 255, 0.3)",
                    }}
                    aria-hidden
                />

                {/* Scrollable content */}
                <div
                    className="relative flex-1 overflow-y-auto scrollbar-hide px-[29px] pt-[27px] pb-[120px]"
                >
                    <AnimatePresence>
                        {messages.map((msg, index) => (
                            <motion.div
                                key={msg.id}
                                className={`flex flex-col gap-[12px] ${index === 0 ? 'mt-[-10px]' : 'mt-[-15px]'}`}
                                initial={{ opacity: 0, y: 20 }}
                                animate={{ opacity: 1, y: 0 }}
                                exit={{ opacity: 0, scale: 0.95 }}
                                transition={{ duration: 0.3 }}
                            >
                                {msg.role === 'user' ? (
                                    <div
                                        className="relative bg-white/10 rounded-[12px] p-[16px] flex flex-col gap-[12px]"
                                        style={{
                                            width: '355px',
                                            marginLeft: '-10px',
                                            background: 'transparent',
                                        }}
                                    >
                                        {/* User Info */}
                                        <div className="flex items-center gap-[10px]">
                                            <div
                                                className="w-[24px] h-[24px] rounded-full overflow-hidden flex items-center justify-center flex-shrink-0"
                                            >
                                                <img src="https://i.pravatar.cc/150?u=lily" alt="User Avatar" className="w-full h-full object-cover" />
                                            </div>
                                            <span
                                                className="text-[#687286] text-[16px] font-normal font-bricolage"
                                                style={{ lineHeight: '20px' }}
                                            >
                                                You
                                            </span>
                                        </div>

                                        <div
                                            className="text-[#030303] text-[16px] font-normal font-bricolage whitespace-pre-wrap"
                                            style={{
                                                lineHeight: '24px',
                                            }}
                                        >
                                            {msg.content}
                                        </div>

                                        {/* Action Buttons */}
                                        <div
                                            className="flex items-center gap-[20px] mt-[4px]"
                                            style={{ height: '24px' }}
                                        >
                                            <button
                                                className="flex items-center gap-[6px] hover:opacity-70 transition-all border-none bg-transparent"
                                                onClick={() => handleCopy(msg.content)}
                                            >
                                                <Copy size={14} className="text-[#776F69]" />
                                                <span className="text-[#776F69] text-[14px] font-normal font-bricolage">Copy</span>
                                            </button>
                                        </div>
                                    </div>
                                ) : (
                                    // Assistant Message
                                    <div
                                        className="relative flex flex-col gap-[12px] p-[16px]"
                                        style={{
                                            width: '355px',
                                            marginLeft: '-10px',
                                        }}
                                    >
                                        {/* Assistant Info */}
                                        <div className="flex items-center gap-[10px]">
                                            <div
                                                className="w-[24px] h-[24px] rounded-full bg-white flex items-center justify-center overflow-hidden flex-shrink-0"
                                            >
                                                <svg width="24" height="24" viewBox="0 0 42 42" fill="none" xmlns="http://www.w3.org/2000/svg">
                                                    <circle cx="21" cy="21" r="21" fill="black" />
                                                    <rect x="11" y="14" width="20" height="14" rx="4" fill="white" />
                                                    <circle cx="16" cy="21" r="2.5" fill="black" />
                                                    <circle cx="26" cy="21" r="2.5" fill="black" />
                                                    <rect x="18" y="24" width="6" height="2" rx="1" fill="black" />
                                                    <rect x="17" y="9" width="8" height="5" rx="2" fill="white" />
                                                    <rect x="8" y="18" width="3" height="6" rx="1.5" fill="white" />
                                                    <rect x="31" y="18" width="3" height="6" rx="1.5" fill="white" />
                                                </svg>
                                            </div>
                                            <span
                                                className="text-[#687286] text-[16px] font-normal font-bricolage"
                                                style={{ lineHeight: '20px' }}
                                            >
                                                Review Assistant
                                            </span>
                                        </div>

                                        {/* Content Area */}
                                        {(msg.data?.thinking || msg.data?.selectedQuestion) && (
                                            <div className="flex flex-col gap-[12px]">
                                                {/* Thinking Block (Gray Small Text) */}
                                                {msg.data?.thinking && (
                                                    <div
                                                        className="text-[#858494] text-[14px] font-normal font-bricolage whitespace-pre-wrap"
                                                        style={{
                                                            lineHeight: '20px',
                                                        }}
                                                    >
                                                        {msg.shouldStream ? (
                                                            <Typewriter
                                                                text={msg.data.thinking}
                                                                speed={10}
                                                                onComplete={() => {
                                                                    // We don't mark as streamed here because we want to stream questions next?
                                                                    // Actually questions are separate.
                                                                    // But the user wants buttons to appear AFTER thinking is done.
                                                                    // So we can mark as streamed, but then "shouldStream" becomes false.
                                                                    // If we mark as streamed, the Typewriter unmounts and plain text renders.
                                                                    // We need a local state to track if thinking is done for THIS render?
                                                                    // Or we can rely on `shouldStream` being false meaning "done".
                                                                    // So if `!msg.shouldStream`, we show buttons.
                                                                    markMessageAsStreamed(msg.id);
                                                                }}
                                                            />
                                                        ) : (
                                                            msg.data.thinking
                                                        )}
                                                    </div>
                                                )}

                                                {/* Selected Question (Appended as Normal Text) */}
                                                {msg.data?.selectedQuestion && (
                                                    <div
                                                        className="text-[#030303] text-[16px] font-normal font-bricolage whitespace-pre-wrap mt-[4px]"
                                                        style={{
                                                            lineHeight: '24px',
                                                        }}
                                                    >
                                                        {msg.data.selectedQuestion}
                                                    </div>
                                                )}
                                            </div>
                                        )}

                                        {/* Suggestion Buttons (Only show if no question selected) */}
                                        {msg.data?.questions && msg.data.questions.length > 0 && !msg.data.selectedQuestion && !msg.shouldStream && (
                                            <div className="flex flex-col gap-[12px] mt-[4px]">
                                                {msg.data.questions.map((q, i) => (
                                                    <motion.div
                                                        key={i}
                                                        onClick={() => handleSuggestionClick(q)}
                                                        className="backdrop-blur-sm shadow-sm hover:bg-white/40 transition-colors cursor-pointer group flex items-center justify-between gap-[16px] px-[24px]"
                                                        whileHover={{ scale: 1.02 }}
                                                        whileTap={{ scale: 0.98 }}
                                                        style={{
                                                            width: '340px',
                                                            minHeight: '60px',
                                                            paddingTop: '12px',
                                                            paddingBottom: '12px',
                                                            borderRadius: '24px',
                                                            border: '1px solid rgba(255, 255, 255, 1)',
                                                            marginLeft: '-3px',
                                                            background: 'rgba(255, 255, 255, 0.3)',
                                                        }}
                                                    >
                                                        <span className="text-[#4A4B52] text-[14px] font-normal font-bricolage flex-1">
                                                            {q}
                                                        </span>
                                                        <ArrowUpRight size={18} className="text-[#858494] group-hover:translate-x-0.5 group-hover:-translate-y-0.5 transition-transform flex-shrink-0" />
                                                    </motion.div>
                                                ))}

                                            </div>
                                        )}

                                        {/* Summaries Display */}
                                        {msg.data?.summaries && msg.data.summaries.length > 0 && (
                                            <div className="flex flex-col gap-[6px]"> {/* Container for summaries */}
                                                {msg.data.summaries.map((summary, index) => (
                                                    <div key={summary.id} className="flex flex-col gap-[12px]">
                                                        <div
                                                            className="relative p-[16px] flex flex-col gap-[12px]"
                                                            style={{
                                                                width: '355px',
                                                                marginLeft: '-10px',
                                                                background: 'transparent',
                                                            }}
                                                        >
                                                            {editingSummaryId === summary.id ? (
                                                                <textarea
                                                                    className="w-full min-h-[150px] p-0 rounded-[8px] border-none bg-transparent text-[#030303] text-[16px] font-normal font-bricolage focus:outline-none scrollbar-hide resize-none"
                                                                    style={{
                                                                        lineHeight: '24px',
                                                                        scrollbarWidth: 'none',
                                                                        msOverflowStyle: 'none'
                                                                    }}
                                                                    value={editingContent}
                                                                    onChange={(e) => setEditingContent(e.target.value)}
                                                                    autoFocus
                                                                />
                                                            ) : (
                                                                <div
                                                                    className="text-[#030303] text-[16px] font-normal font-bricolage whitespace-pre-wrap"
                                                                    style={{
                                                                        lineHeight: '24px',
                                                                    }}
                                                                >
                                                                    {msg.shouldStream ? (
                                                                        <Typewriter
                                                                            text={msg.data!.summaries!.length > 1 ? `${index + 1}. ${summary.summary}` : summary.summary}
                                                                            speed={10}
                                                                            onComplete={() => markMessageAsStreamed(msg.id)}
                                                                        />
                                                                    ) : (
                                                                        msg.data!.summaries!.length > 1 ? `${index + 1}. ${summary.summary}` : summary.summary
                                                                    )}
                                                                </div>
                                                            )}

                                                            {/* Action Buttons */}
                                                            {/* Only show buttons if not streaming */}
                                                            {!msg.shouldStream && (
                                                                <div
                                                                    className="flex items-center gap-[20px] mt-[4px]"
                                                                    style={{ height: '24px' }}
                                                                >
                                                                    {editingSummaryId === summary.id ? (
                                                                        <button
                                                                            className="flex items-center gap-[6px] hover:opacity-70 transition-all border-none bg-[#D8E9FF] px-[12px] py-[4px] rounded-[12px]"
                                                                            onClick={() => handleSaveSummary(summary.id)}
                                                                        >
                                                                            <Send size={14} className="text-[#030303]" />
                                                                            <span className="text-[#030303] text-[14px] font-bold font-bricolage">Save</span>
                                                                        </button>
                                                                    ) : (
                                                                        <button
                                                                            className="flex items-center gap-[6px] hover:opacity-70 transition-all border-none bg-transparent"
                                                                            onClick={() => handleEditSummary(summary.id, summary.summary)}
                                                                        >
                                                                            <SquarePen size={14} className="text-[#776F69]" />
                                                                            <span className="text-[#776F69] text-[14px] font-normal font-bricolage">Edit</span>
                                                                        </button>
                                                                    )}
                                                                    <button
                                                                        className="flex items-center gap-[6px] hover:opacity-70 transition-all border-none bg-transparent"
                                                                        onClick={() => handleCopy(summary.summary)}
                                                                    >
                                                                        <Copy size={14} className="text-[#776F69]" />
                                                                        <span className="text-[#776F69] text-[14px] font-normal font-bricolage">Copy</span>
                                                                    </button>
                                                                </div>
                                                            )}
                                                        </div>
                                                    </div>
                                                ))}
                                            </div>
                                        )}
                                    </div>
                                )}
                            </motion.div>
                        ))}
                    </AnimatePresence>

                    {
                        isLoading && (
                            <div className="flex items-center justify-center p-4">
                                <span className="text-gray-400 text-sm animate-pulse">Thinking...</span>
                            </div>
                        )
                    }
                    <div ref={messagesEndRef} />
                </div >
            </div >

            {/* Bottom Input Area */}
            < div
                className="relative z-20 flex-shrink-0 flex flex-col items-center justify-end pb-[35px]"
                style={{
                    width: '100%',
                    height: 110,
                    background: "rgba(255, 255, 255, 0.03)", // Matches top header transparency
                }
                }
            >
                {/* One-click Summary Button */}
                {
                    messages.length > 0 &&
                    messages[messages.length - 1].role === 'assistant' &&
                    messages[messages.length - 1].data?.questions &&
                    messages[messages.length - 1].data!.questions!.length > 0 &&
                    !messages[messages.length - 1].data?.selectedQuestion && (
                        <motion.div
                            onClick={() => handleSummary()}
                            className="absolute left-1/2 -translate-x-1/2 flex items-center justify-center cursor-pointer hover:opacity-80 transition-opacity"
                            initial={{ scale: 0, opacity: 0 }}
                            animate={{ scale: 1, opacity: 1 }}
                            whileHover={{ scale: 1.05 }}
                            whileTap={{ scale: 0.95 }}
                            style={{
                                bottom: '130px',
                                width: '80px',
                                height: '26px',
                                background: '#FFFFFF',
                                borderRadius: '13px', // Capsule
                                boxShadow: '0 2px 6px rgba(0,0,0,0.1)',
                                zIndex: 30,
                            }}

                        >
                            <span className="text-[#4A4B52] text-[12px] font-normal font-bricolage">
                                一键总结
                            </span>
                        </motion.div>
                    )
                }

                <div className="flex items-center gap-[12px] px-[20px] w-full mb-[8px]">
                    {/* Input Field Container */}
                    <div
                        className="flex items-center gap-[12px] px-[20px] backdrop-blur-md"
                        style={{
                            width: '287px',
                            height: '56px',
                            background: isRecording ? 'rgba(255, 100, 100, 0.2)' : 'rgba(255, 255, 255, 0.3)',
                            borderRadius: '30px',
                            boxShadow: '0 4px 10px rgba(0, 0, 0, 0.2)',
                            marginLeft: '21px',
                            border: isRecording ? '1px solid #ff4444' : '1px solid #FFFFFF',
                            transition: 'all 0.3s ease'
                        }}
                    >
                        <motion.div
                            animate={isRecording ? { scale: [1, 1.2, 1], opacity: [1, 0.7, 1] } : {}}
                            transition={{ repeat: Infinity, duration: 1.5 }}
                        >
                            <Mic
                                size={20}
                                className={`cursor-pointer hover:text-gray-600 ${isRecording ? 'text-red-500' : 'text-[#858494]'}`}
                                onMouseDown={handleRecordStart}
                                onMouseUp={handleRecordStop}
                                onTouchStart={handleRecordStart}
                                onTouchEnd={handleRecordStop}
                            />
                        </motion.div>
                        <input
                            type="text"
                            placeholder={isRecording ? "Recording..." : "Ask me anything..."}
                            className="flex-1 bg-transparent border-none outline-none text-[#030303] text-[15px] placeholder:text-[#858494] font-rubik"
                            value={inputValue}
                            onChange={(e) => setInputValue(e.target.value)}
                            onKeyDown={(e) => e.key === 'Enter' && handleSend(inputValue)}
                        />
                        <Image size={20} className="text-[#858494] cursor-pointer hover:text-gray-600" style={{ display: 'none' }} />
                    </div>

                    {/* Send Button */}
                    <motion.button
                        className="w-[54px] h-[54px] rounded-full flex items-center justify-center transition-all hover:bg-gray-50 active:scale-95"
                        style={{
                            background: '#FFFFFF',
                            border: '1px solid #FFFFFF',
                            boxShadow: '0 4px 10px rgba(0, 0, 0, 0.2)',
                        }}
                        onClick={() => handleSend(inputValue)}
                        whileHover={{ scale: 1.05 }}
                        whileTap={{ scale: 0.95 }}
                    >
                        <SendHorizonal size={22} className="text-[#D8E9FF] -rotate-45" />
                    </motion.button>
                </div>
                <HomeIndicator />
            </div >
        </div >
    );
}
