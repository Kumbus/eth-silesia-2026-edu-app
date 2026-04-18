'use client';

import { Lock, Play } from 'lucide-react';
import Link from 'next/link';

export const LocationNode = ({
  location,
  isUnlocked,
  isCurrent,
}: {
  location: { x: number; y: number; name: string; slug?: string; id: string; image?: string; imageOffsetX?: string; imageOffsetY?: string; imageWidth?: string };
  isUnlocked: boolean;
  isCurrent: boolean;
}) => {
  const imgOffsetX = location.imageOffsetX ?? '0px';
  const imgOffsetY = location.imageOffsetY ?? '8px';
  const imgWidth = location.imageWidth ?? '30vh';

  const NodeContent = (
    <div
      className="absolute group transform -translate-x-1/2 -translate-y-1/2"
      style={{ left: `${location.x}%`, top: `${location.y}%` }}
      title={location.name}
    >
      {location.image && (
        <img
          src={location.image}
          alt={location.name}
          style={{
            left: '50%',
            top: `calc(100% + ${imgOffsetY})`,
            transform: `translateX(calc(-50% + ${imgOffsetX}))`,
            width: imgWidth,
          }}
          className="absolute h-auto max-w-none object-contain rounded transition duration-200 filter brightness-90 group-hover:brightness-125 pointer-events-none"
        />
      )}

      <div
        className={`${!isUnlocked ? 'bg-gray-400 border-gray-600 opacity-80 cursor-not-allowed' : isCurrent ? 'bg-yellow-400 border-white animate-bounce hover:scale-110 shadow-[0_0_20px_rgba(250,204,21,0.8)] cursor-pointer' : 'bg-red-500 border-white hover:scale-125 hover:bg-red-400 shadow-[0_0_15px_rgba(239,68,68,0.7)] cursor-pointer'} rounded-full border-4 flex items-center justify-center transition-transform duration-200 z-10 w-[8vh] h-[8vh]`}
      >
        {!isUnlocked && <Lock className="w-3/5 h-3/5 text-gray-700" />}
        {isCurrent && <Play className="w-3/5 h-3/5 text-black ml-1" />}

        <div className="absolute top-[calc(100%+0.5rem)] whitespace-nowrap bg-black/75 text-white text-xs px-2 py-1 rounded font-mono pointer-events-none -translate-x-1/2 left-1/2">
          {location.name}
        </div>
      </div>
    </div>
  );

  if (isUnlocked && location.slug) {
    return <Link href={`/location/${location.slug}`}>{NodeContent}</Link>;
  }

  return NodeContent;
};
