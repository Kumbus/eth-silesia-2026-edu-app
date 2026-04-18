'use client';

import React from 'react';

export default function LocationBackground({ slug, fallback }: { slug: string; fallback?: string }) {
  const src = `/images/bgs/${slug}_inside.png`;
  const bgImage = typeof window !== 'undefined' ? src : src; // keep SSR-safe

  return (

    <div
      aria-hidden
      className="fixed inset-0 bg-[red] z-1 pointer-events-none"
      style={{
        backgroundImage: `url('${bgImage}')`,

        backgroundColor: 'rgba(0,0,0,0.5)',
        backgroundSize: 'cover',
        backgroundPosition: 'center',
      }}
    >
      <div className="absolute inset-0 bg-black/50" />
    </div>
  );
}
