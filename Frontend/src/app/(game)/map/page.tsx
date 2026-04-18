'use client';

import { LocationNode } from '@/components/map/LocationNode';
import { useGameStore } from '@/store/useGameStore';
import { useEffect, useState } from 'react';

import { mapLocations } from '@/components/map/mapLocations';



export default function MapPage() {
  const { playerLevel } = useGameStore();

  const [isMounted, setIsMounted] = useState(false);
  useEffect(() => {
    setIsMounted(true);
  }, []);

  if (!isMounted) return null;

  return (
    <div
      className='w-full h-screen bg-sky-400 flex items-center justify-center overflow-hidden relative'
      style={{
        backgroundImage: "url('/images/map-final.png')",
        backgroundSize: 'cover',
        backgroundPosition: 'center',
        backgroundColor: '#86efac',
      }}>

    </div>
  );
}
