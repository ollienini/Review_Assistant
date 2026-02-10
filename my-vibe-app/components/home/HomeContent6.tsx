'use client';

import React, { useState, useEffect, Suspense } from "react";
import { motion } from "framer-motion";
import { ChevronLeft, SquarePen, Send, Trash2 } from "lucide-react";
import { useRouter, useSearchParams } from 'next/navigation';
import HomeIndicator from "@/components/home/HomeIndicator";
import Link from "next/link";

interface ProjectDetail {
    id: number;
    title: string;
    summary: string;
    created_at: string;
}

function Content() {
    const router = useRouter();
    const searchParams = useSearchParams();
    const id = searchParams.get('id');
    const [project, setProject] = useState<ProjectDetail | null>(null);
    const [loading, setLoading] = useState(true);
    const [isEditing, setIsEditing] = useState(false);
    const [editTitle, setEditTitle] = useState('');
    const [editSummary, setEditSummary] = useState('');

    useEffect(() => {
        if (!id) {
            setLoading(false);
            return;
        }

        fetch(`/api/projects/${id}`)
            .then(res => {
                if (!res.ok) throw new Error('Project not found');
                return res.json();
            })
            .then(data => {
                setProject(data);
                setEditTitle(data.title);
                setEditSummary(data.summary);
                setLoading(false);
            })
            .catch(err => {
                console.error('Failed to fetch project:', err);
                setLoading(false);
            });
    }, [id]);

    const handleEditToggle = () => {
        if (!project) return;
        if (!isEditing) {
            // Enter edit mode: Reset edits to current project values (already set in fetch, but good to ensure)
            setEditTitle(project.title);
            setEditSummary(project.summary);
        }
        setIsEditing(!isEditing);
    };

    const handleDelete = async () => {
        if (!project) return;
        // Simple confirmation
        if (!window.confirm("Are you sure you want to delete this project?")) return;

        setLoading(true);
        try {
            const response = await fetch(`/api/debug/projects/${project.id}`, {
                method: 'DELETE',
            });

            if (!response.ok) throw new Error('Failed to delete project');

            // Navigate back to home
            router.push('/');
        } catch (error) {
            console.error('Error deleting project:', error);
            alert('Failed to delete project');
            setLoading(false);
        }
    };

    const handleSave = async () => {
        if (!project) return;
        setLoading(true);
        try {
            const response = await fetch(`/api/projects/${project.id}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    title: editTitle,
                    summary: editSummary
                })
            });

            if (!response.ok) throw new Error('Failed to update project');

            const updatedProject = await response.json(); // Assuming AP returns updated object or we construct it
            // Based on backend, it returns result dict. Let's update local state manually or refetch.
            // Backend returns: {"status": "success", "message": ...}
            // We should just update local state.

            setProject(prev => prev ? { ...prev, title: editTitle, summary: editSummary } : null);
            setIsEditing(false);
        } catch (error) {
            console.error('Error saving project:', error);
        } finally {
            setLoading(false);
        }
    };

    const formatDate = (dateString: string) => {
        try {
            const date = new Date(dateString);
            return `${date.getFullYear()}.${String(date.getMonth() + 1).padStart(2, '0')}.${String(date.getDate()).padStart(2, '0')}`;
        } catch (e) {
            return dateString;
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
                            width: '57px',
                            height: '20px',
                            fontFamily: "'Alibaba PuHuiTi 2.0', sans-serif",
                            fontSize: '17px',
                            fontWeight: 400,
                            lineHeight: '20px',
                            textAlign: 'center',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center'
                        }}
                    >
                        History
                    </span>
                </nav>
            </div>

            {/* Content Area */}
            <div className="relative flex-1 min-h-0 flex flex-col overflow-hidden">
                {/* Scrollable content */}
                <div
                    className="relative flex-1 overflow-y-auto scrollbar-hide px-[29px] pt-[27px] pb-[120px]"
                >
                    {/* Edit Button */}
                    <button
                        type="button"
                        className="absolute right-[21px] top-[27px] flex items-center justify-center"
                        style={{
                            width: '28px',
                            height: '20px',
                            background: 'rgba(216, 233, 255, 0.4)',
                            borderRadius: '4px',
                            border: 'none',
                            outline: 'none',
                            cursor: 'pointer'
                        }}
                        aria-label="Edit"
                        onClick={handleEditToggle}
                    >
                        <SquarePen size={12} color="#776F69" strokeWidth={2} />
                    </button>

                    {loading ? (
                        <div className="flex items-center justify-center h-full">
                            <span className="text-gray-400">Loading...</span>
                        </div>
                    ) : project ? (
                        <motion.div
                            initial={{ opacity: 0, y: 10 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ duration: 0.4 }}
                        >
                            {/* Quiz title + date */}
                            {/* Title & Date */}
                            <div className="pr-8">
                                {isEditing ? (
                                    <input
                                        type="text"
                                        className="w-full bg-transparent border-none outline-none text-[#687286] text-[19px] font-semibold font-rubik"
                                        style={{ lineHeight: '24px' }}
                                        value={editTitle}
                                        onChange={(e) => setEditTitle(e.target.value)}
                                    />
                                ) : (
                                    <h1
                                        className="text-[#687286]"
                                        style={{
                                            fontFamily: "var(--font-rubik), sans-serif",
                                            fontSize: '19px',
                                            fontWeight: 600,
                                            lineHeight: '24px',
                                        }}
                                    >
                                        {project.title}
                                    </h1>
                                )}
                                <p
                                    className="text-[#858494]"
                                    style={{
                                        height: '18px',
                                        fontFamily: "var(--font-rubik), sans-serif",
                                        fontSize: '14px',
                                        fontWeight: 400,
                                        lineHeight: '18px',
                                        marginTop: '6px'
                                    }}
                                >
                                    {formatDate(project.created_at)}
                                </p>
                            </div>

                            {/* Body Text / Editor */}
                            {isEditing ? (
                                <textarea
                                    className="w-full min-h-[300px] mt-[15px] p-0 rounded-[8px] border-none bg-transparent text-[#030303] text-[17px] font-normal font-bricolage focus:outline-none scrollbar-hide resize-none"
                                    style={{
                                        lineHeight: '25.5px',
                                        scrollbarWidth: 'none',
                                        msOverflowStyle: 'none',
                                        fontFamily: "var(--font-bricolage), sans-serif",
                                    }}
                                    value={editSummary}
                                    onChange={(e) => setEditSummary(e.target.value)}
                                />
                            ) : (
                                <div
                                    className="text-[#030303] whitespace-pre-wrap font-bricolage"
                                    style={{
                                        width: '380px',
                                        fontFamily: "var(--font-bricolage), sans-serif",
                                        fontSize: '17px',
                                        fontWeight: 400,
                                        lineHeight: '25.5px', // 1.5 * 17px
                                        marginTop: '15px'
                                    }}
                                >
                                    {project.summary.replace(/\\n/g, '\n')}
                                </div>
                            )}

                            {/* Save and Delete Buttons */}
                            {isEditing && (
                                <div className="mt-4 flex justify-end gap-2">
                                    <button
                                        className="flex items-center gap-[6px] hover:opacity-70 transition-all border-none bg-[#FFD8D8] px-[12px] py-[4px] rounded-[12px]"
                                        onClick={handleDelete}
                                        disabled={loading}
                                    >
                                        <Trash2 size={14} className="text-[#D32F2F]" />
                                        <span className="text-[#D32F2F] text-[14px] font-bold font-bricolage">Delete</span>
                                    </button>
                                    <button
                                        className="flex items-center gap-[6px] hover:opacity-70 transition-all border-none bg-[#D8E9FF] px-[12px] py-[4px] rounded-[12px]"
                                        onClick={handleSave}
                                        disabled={loading}
                                    >
                                        <Send size={14} className="text-[#030303]" />
                                        <span className="text-[#030303] text-[14px] font-bold font-bricolage">Save</span>
                                    </button>
                                </div>
                            )}
                        </motion.div>
                    ) : (
                        <div className="flex items-center justify-center h-full">
                            <span className="text-gray-400">Project not found</span>
                        </div>
                    )}
                </div>
            </div>

            {/* Bottom Bar Integration */}
            <div
                className="relative z-10 flex-shrink-0 flex flex-col items-center justify-end"
                style={{
                    width: '100%',
                    height: 85,
                    background: "rgba(255, 255, 255, 0.1)",
                    backdropFilter: "blur(25px)",
                    WebkitBackdropFilter: "blur(25px)",
                }}
            >
                <HomeIndicator />
            </div>
        </div>
    );
}

export default function HomeContent6() {
    return (
        <Suspense fallback={<div className="w-full h-full bg-white flex items-center justify-center">Loading...</div>}>
            <Content />
        </Suspense>
    );
}
