'use client';

import React from "react";
import { motion, AnimatePresence } from "framer-motion";
import { ChevronLeft, SquarePen, Copy, ArrowUpRight, Mic, Image, SendHorizonal, User, RotateCcw, Send } from "lucide-react";
import HomeIndicator from "@/components/home/HomeIndicator";
import Link from "next/link";
import { Typewriter } from "@/components/ui/Typewriter";

const ASSISTANT_STORY = `Once upon a time, in the quaint town of Meadowville, there lived a spirited high school student named Lily. Lily was known for her enthusiasm for learning and her adventurous spirit. One crisp autumn morning, as she set out for school, little did she know that this ordinary day would turn into an extraordinary adventure.

As Lily walked down the familiar path to school, she noticed a peculiar-looking map lying on the ground. Being the curious soul that she was, she picked it up and examined it closely. To her surprise, the map seemed to lead to a hidden place in the nearby forest. Ignoring her initial hesitation, Lily decided to follow the mysterious map, her backpack slung over one should`;

interface Message {
    role: 'user' | 'assistant';
    content: string;
    id?: number;
    skipAnimation?: boolean;
}

export default function HomeContent4() {
    const [messages, setMessages] = React.useState<Message[]>([]);
    const [inputValue, setInputValue] = React.useState('');
    const [isRecording, setIsRecording] = React.useState(false);
    const [isLoading, setIsLoading] = React.useState(false);
    const [editingIndex, setEditingIndex] = React.useState<number | null>(null);
    const [editingContent, setEditingContent] = React.useState('');

    const handleSend = async () => {
        if (!inputValue.trim()) return;

        const userMessage: Message = { role: 'user', content: inputValue };
        setMessages((prev) => [...prev, userMessage]);
        setInputValue('');
        setIsLoading(true);

        try {
            console.log("SENDING REQUEST TO /api/process", { text: inputValue, mode: 'quick' });
            const response = await fetch('/api/process', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    text: inputValue,
                    mode: 'quick'
                }),
            });
            console.log("RESPONSE STATUS:", response.status);
            const data = await response.json();
            console.log("RESPONSE DATA:", data);

            // Construct assistant message from backend response
            const formatContent = (content: string) => content ? content.replace(/\\n/g, '\n') : '';
            const assistantContent = `${formatContent(data.summary)}\n\n${formatContent(data.message)}`.trim();
            const assistantMessage: Message = {
                role: 'assistant',
                content: assistantContent,
                id: data.project_id
            };
            setMessages((prev) => [...prev, assistantMessage]);
        } catch (error) {
            console.error('Error sending message:', error);
            const errorMessage: Message = { role: 'assistant', content: "Sorry, I encountered an error. Please try again." };
            setMessages((prev) => [...prev, errorMessage]);
        } finally {
            setIsLoading(false);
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

    const handleImageUpload = () => {
        // Mock image upload
        setInputValue((prev) => prev + " [Image Uploaded] ");
    };

    const handleCopy = async (content: string) => {
        try {
            await navigator.clipboard.writeText(content);
            // Optional: You could add a temporary "Copied!" toast/feedback here
        } catch (err) {
            console.error('Failed to copy text: ', err);
        }
    };

    const handleEdit = (index: number) => {
        setEditingIndex(index);
        setEditingContent(messages[index].content);
    };

    const handleSave = async (index: number) => {
        const msg = messages[index];
        if (!msg.id) return;

        setIsLoading(true);
        try {
            // Split content into summary and message if possible
            const parts = editingContent.split('\n\n');
            const summary = parts[0];
            const cheerUpMessage = parts.slice(1).join('\n\n');

            const response = await fetch(`/api/projects/${msg.id}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    summary: summary,
                    cheer_up_message: cheerUpMessage
                }),
            });

            if (response.ok) {
                const newMessages = [...messages];
                newMessages[index] = { ...msg, content: editingContent, skipAnimation: true };
                setMessages(newMessages);
                setEditingIndex(null);
            } else {
                console.error('Failed to save message updates');
            }
        } catch (error) {
            console.error('Error saving message:', error);
        } finally {
            setIsLoading(false);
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

                {/* Right side icons - Cellular, WiFi, Battery */}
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
                        self-talking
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
                    {messages.length === 0 ? (
                        // Empty State - can be left blank or show a placeholder if desired, currently blank as per requirements
                        <></>
                    ) : (
                        <AnimatePresence>
                            {messages.map((msg, index) => (
                                <motion.div
                                    key={index}
                                    className={`flex flex-col gap-[12px] mb-[0px] ${index === 0 ? 'mt-[-10px]' : 'mt-[-15px]'}`}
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
                                            {/* Action Buttons for User */}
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
                                        <div
                                            className="relative flex flex-col gap-[12px] p-[16px]"
                                            style={{
                                                width: '355px',
                                                marginLeft: '-10px',
                                            }}
                                        >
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
                                            {editingIndex === index ? (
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
                                                    {msg.skipAnimation ? (
                                                        msg.content
                                                    ) : (
                                                        <Typewriter text={msg.content} speed={20} />
                                                    )}
                                                </div>
                                            )}
                                            {/* Action Buttons for Assistant */}
                                            <div
                                                className="flex items-center gap-[20px] mt-[4px]"
                                                style={{ height: '24px' }}
                                            >
                                                {editingIndex === index ? (
                                                    <button
                                                        className="flex items-center gap-[6px] hover:opacity-70 transition-all border-none bg-[#D8E9FF] px-[12px] py-[4px] rounded-[12px]"
                                                        onClick={() => handleSave(index)}
                                                    >
                                                        <Send size={14} className="text-[#030303]" />
                                                        <span className="text-[#030303] text-[14px] font-bold font-bricolage">Save</span>
                                                    </button>
                                                ) : (
                                                    <button
                                                        className="flex items-center gap-[6px] hover:opacity-70 transition-all border-none bg-transparent"
                                                        onClick={() => handleEdit(index)}
                                                    >
                                                        <SquarePen size={14} className="text-[#776F69]" />
                                                        <span className="text-[#776F69] text-[14px] font-normal font-bricolage">Edit</span>
                                                    </button>
                                                )}
                                                <button
                                                    className="flex items-center gap-[6px] hover:opacity-70 transition-all border-none bg-transparent"
                                                    onClick={() => handleCopy(msg.content)}
                                                >
                                                    <Copy size={14} className="text-[#776F69]" />
                                                    <span className="text-[#776F69] text-[14px] font-normal font-bricolage">Copy</span>
                                                </button>
                                            </div>
                                        </div>
                                    )}
                                </motion.div>
                            ))}
                        </AnimatePresence>
                    )}
                    {isLoading && (
                        <div className="flex justify-center p-4">
                            <span className="text-gray-400">Thinking...</span>
                        </div>
                    )}
                </div>
            </div>

            {/* Bottom Input Area */}
            <div
                className="relative z-20 flex-shrink-0 flex flex-col items-center justify-end pb-[35px]"
                style={{
                    width: '100%',
                    height: 110,
                    background: "rgba(255, 255, 255, 0.03)",
                }}
            >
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
                                className={`${isRecording ? 'text-red-500' : 'text-[#858494]'} cursor-pointer hover:text-gray-600 select-none`}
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
                            onKeyDown={(e) => e.key === 'Enter' && handleSend()}
                        />
                        <Image
                            size={20}
                            className="text-[#858494] cursor-pointer hover:text-gray-600"
                            onClick={handleImageUpload}
                            style={{ display: 'none' }} // Hidden as per user request
                        />
                    </div>

                    {/* Send Button */}
                    <motion.button
                        className="w-[54px] h-[54px] rounded-full flex items-center justify-center transition-all hover:bg-gray-50 active:scale-95"
                        style={{
                            background: '#FFFFFF',
                            border: '1px solid #FFFFFF',
                            boxShadow: '0 4px 10px rgba(0, 0, 0, 0.2)',
                        }}
                        onClick={handleSend}
                        whileHover={{ scale: 1.05 }}
                        whileTap={{ scale: 0.95 }}
                    >
                        <SendHorizonal size={22} className="text-[#D8E9FF] -rotate-45" />
                    </motion.button>
                </div>
                <HomeIndicator />
            </div>
        </div>
    );
}
