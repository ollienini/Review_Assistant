"use client";

import React from "react";
import { ChevronRight, MessageCircle, History } from "lucide-react";

const listItems = [
  { title: "Statistics Math Quiz", subtitle: "2026.02.02" },
  { title: "Statistics Math Quiz", subtitle: "2026.02.01" },
  { title: "Statistics Math Quiz", subtitle: "2026.01.28" },
  { title: "Statistics Math Quiz", subtitle: "2026.01.20" },
  { title: "Statistics Math Quiz", subtitle: "2026.01.15" },
];

export default function DesignPage() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-[#111] p-4">
      <div
        className="relative w-[430px] min-h-[932px] max-h-[932px] overflow-hidden rounded-[2rem] shadow-2xl"
        style={{
          background:
            "radial-gradient(100% 59% at 50% 50%, rgba(219, 255, 246, 0.2) 18%, #D8E9FF 42%, #FFFFFF 71%, #F7F1E5 95%), #F7F1E5",
        }}
      >
        <header className="relative z-10 h-8 flex items-center justify-between px-4">
          <span className="text-[11px] text-[#687286] font-medium tracking-wide">
            9:41
          </span>
          <div className="flex items-center gap-1">
            <span className="text-[11px] text-[#687286]">100%</span>
            <svg className="w-5 h-4 text-[#687286]" viewBox="0 0 21 11" fill="currentColor">
              <path d="M2 1h17v8H2V1z" />
              <path d="M0 3h2v6H0z" />
            </svg>
          </div>
        </header>

        <span className="absolute left-[28.35px] top-[171.53px] z-10 text-[14px] text-[#4A4B52]">With</span>

        <section className="relative z-10 pl-[29px] pr-4 pt-[88px] pb-3">
          <h1 className="text-[24px] font-bold text-[#4A4B52]">Start a new chat</h1>
          <div className="flex items-center gap-2 mt-2">
            <div className="w-8 h-8 rounded-full bg-[#141519] flex items-center justify-center flex-shrink-0">
              <MessageCircle className="w-4 h-4 text-white" />
            </div>
          </div>
          <p className="text-[26px] font-bold text-[#6A5AE0] mt-2">AI Review Assistant</p>
        </section>

        <div className="relative z-10 h-px bg-white/10 mx-4" />

        <div
          className="absolute z-10 rounded-2xl backdrop-blur-xl border border-white/30 overflow-hidden flex flex-col p-4"
          style={{
            left: "18px",
            top: "287px",
            width: "90.51%",
            height: "60.09%",
            opacity: 1,
            background: "rgba(255, 255, 255, 0.4)",
            boxShadow: "0 4px 24px rgba(0,0,0,0.06), 0 1px 3px rgba(0,0,0,0.04), inset 0 0 0 1px rgba(255,255,255,0.5)",
          }}
        >
          <div className="flex items-center gap-2 mb-4 flex-shrink-0">
            <History className="w-5 h-5 text-[#687286]" />
            <h2 className="text-[18px] font-bold text-[#141519]">History</h2>
          </div>
          <div className="flex-1 min-h-0 overflow-y-auto space-y-2">
            {listItems.map((item, i) => (
              <button
                key={i}
                type="button"
                className="w-full flex items-center gap-4 rounded-[14px] p-[7px] text-left transition-opacity hover:opacity-90 active:opacity-95 backdrop-blur-xl border border-white/30"
                style={{
                  background:
                    "linear-gradient(118deg, rgba(255, 255, 255, 0.55) 2%, rgba(239, 244, 252, 0.85) 140%)",
                  boxShadow:
                    "0 4px 14px rgba(0,0,0,0.08), 0 1px 3px rgba(0,0,0,0.04), inset 0 0 0 1px rgba(255,255,255,0.5)",
                }}
              >
                <div
                  className="flex-shrink-0 w-[70px] h-[67px] rounded-xl overflow-hidden flex items-center justify-center bg-[#E0E7FF] border border-[#A7B9FF]/50 shadow-sm"
                  style={{
                    boxShadow: "inset 0 1px 2px rgba(255,255,255,0.5), 0 1px 3px rgba(110, 125, 246, 0.2)",
                  }}
                >
                  <div className="flex gap-0.5 items-end h-8">
                    <span className="w-1.5 bg-[#6E7DF6] rounded-full h-6" />
                    <span className="w-1.5 bg-[#6E7DF6] rounded-full h-8" />
                    <span className="w-1.5 bg-[#6E7DF6] rounded-full h-7" />
                  </div>
                </div>
                <div className="flex-1 min-w-0 py-1">
                  <p className="text-[15px] font-medium text-[#141519] truncate">
                    {item.title}
                  </p>
                  <p className="text-[12px] text-[#858494] mt-0.5">{item.subtitle}</p>
                </div>
                <div className="flex-shrink-0 w-6 h-6 rounded-full bg-white/10 flex items-center justify-center">
                  <ChevronRight className="w-4 h-4 text-[#7A808C]" />
                </div>
              </button>
            ))}
          </div>
        </div>

        <div
          className="absolute z-10 rounded-full flex items-center justify-center"
          style={{
            left: "159.82px",
            top: "842.64px",
            width: "28.13%",
            height: "1.68%",
            opacity: 1,
            background: "#141519",
          }}
        >
          <span className="text-[16px] font-bold text-white">Hold to chat</span>
        </div>
      </div>
    </div>
  );
}
