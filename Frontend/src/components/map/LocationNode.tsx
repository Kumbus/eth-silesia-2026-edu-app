"use client";

import { Lock, Play } from "lucide-react";
import Image from "next/image";
import Link from "next/link";

export const LocationNode = ({
  location,
  isUnlocked,
  isCurrent,
}: {
  location: {
    x: number;
    y: number;
    name: string;
    slug?: string;
    id: string;
    image?: string;
    imageOffsetX?: string;
    imageOffsetY?: string;
    imageWidth?: string;
  };
  isUnlocked: boolean;
  isCurrent: boolean;
}) => {
  const imgOffsetX = location.imageOffsetX ?? "0px";
  const imgOffsetY = location.imageOffsetY ?? "8px";
  const imgWidth = location.imageWidth ?? "30vh";

  const NodeContent = (
    <div
      className="absolute group"
      style={{ left: `${location.x}%`, top: `${location.y}%` }}
      title={location.name}
    >
      {location.image && (
        <Image
          src={location.image}
          alt={location.name}
          width={800}
          height={800}
          style={{
            left: "50%",
            top: `calc(100% + ${imgOffsetY})`,
            transform: `translateX(calc(-50% + ${imgOffsetX}))`,
            width: imgWidth,
          }}
          className="absolute z-10 h-auto max-w-none object-contain rounded transition duration-200 filter brightness-90 group-hover:brightness-125 pointer-events-none"
        />
      )}

      <div className="relative z-30 -translate-x-1/2 -translate-y-1/2 pointer-events-auto">
        <div
          className={`${!isUnlocked ? "bg-gray-400 border-gray-600 opacity-80 cursor-not-allowed" : isCurrent ? "bg-yellow-400 border-white animate-bounce hover:scale-110  cursor-pointer" : "bg-red-500 border-white hover:scale-125 hover:bg-red-400 cursor-pointer"} relative rounded-full border-6 flex items-center justify-center transition-transform duration-200 w-[8vh] h-[8vh]`}
        >
          {!isUnlocked ? (
            <Lock className="w-3/5 h-3/5 text-gray-700" />
          ) : (
            <Play strokeWidth={4} className="w-3/5 h-3/5 text-white  ml-1" />
          )}

          <div className="absolute top-[calc(100%+0.5rem)] whitespace-nowrap rounded-2xl px-4 font-bold bg-black/80 text-white text-lg px-2 py-1 rounded pointer-events-none -translate-x-1/2 left-1/2">
            {location.name}
          </div>
        </div>
      </div>
    </div>
  );

  if (isUnlocked && location.slug) {
    return <Link href={`/location/${location.slug}`}>{NodeContent}</Link>;
  }

  return NodeContent;
};
