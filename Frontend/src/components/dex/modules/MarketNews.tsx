"use client";

import { Loader2 } from "lucide-react";
import Image from "next/image";
import type { MarketEvent } from "../types";

const MARKET_NEWS_IMAGES = [
  "/images/icons/flat-alert.jpg",
  "/images/icons/btc.jpg",
];

function getDeterministicImage(key: string, images: string[]) {
  if (images.length === 0) return "";

  let hash = 0;
  for (let i = 0; i < key.length; i += 1) {
    hash = (hash * 31 + key.charCodeAt(i)) >>> 0;
  }

  return images[hash % images.length];
}

interface MarketNewsProps {
  events: MarketEvent[];
  loading: boolean;
  hasMore: boolean;
  lastEventRef: (node: HTMLDivElement | null) => void;
}

export default function MarketNews({
  events,
  loading,
  lastEventRef,
}: MarketNewsProps) {
  return (
    <aside className="w-100 h-[80vh] shrink-0 pr-[24px] flex-col bg-[#111318] overflow-hidden">
      <div className="px-4 py-5 flex items-center gap-2">
        <Loader2
          size={15}
          className={`text-violet-400 ${loading ? "animate-spin" : "hidden"}`}
        />
        <Image src="/images/icons/globe.png" width={24} height={24} alt="xD" />
        <span className="text-md font-bold uppercase tracking-wider text-slate-400">
          World Events
        </span>
      </div>
      <div className="flex-1 overflow-y-auto custom-scrollbar divide-y divide-white/5">
        {events.map((e, idx) => {
          const isUrgent = e.severity >= 2;
          const timeAgo = Math.floor(
            (Date.now() - new Date(e.created_at).getTime()) / 60000,
          );
          const imageUrl = getDeterministicImage(
            e.id || e.title,
            MARKET_NEWS_IMAGES,
          );

          return (
            <div
              key={e.id}
              ref={idx === events.length - 1 ? lastEventRef : null}
              className={`px-4 py-3 hover:bg-white/5 cursor-pointer border-b-0 mb-4 ml-4 transition-all rounded-xl bg-[rgba(255,255,255,0.05)] ${
                isUrgent ? "border-l-slate-500 " : "border-transparent"
              }`}
            >
              <div className="grid gap-4 grid-cols-[50px_auto]">
                <div
                  style={{ backgroundImage: `url('${imageUrl}')` }}
                  className="bg-cover h-[50px] w-[50px] rounded-lg"
                ></div>
                <div className="flex b-1 flex flex-col">
                  <span className="text-[10px] text-slate-600 font-bold">
                    {timeAgo === 0 ? "Now" : `${timeAgo}m ago`}
                  </span>
                  <p className="text-md font-bold text-white mb-1 leading-tight">
                    {e.title}
                  </p>
                </div>
              </div>
              <p className="text-md text-slate-400 leading-5 mb-1">
                {e.content}
              </p>
            </div>
          );
        })}
        {loading && (
          <div className="p-4 flex justify-center">
            <Loader2 className="animate-spin text-slate-700" size={20} />
          </div>
        )}
      </div>
    </aside>
  );
}
