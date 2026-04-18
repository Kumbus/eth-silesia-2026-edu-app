'use client';

import { LocationNode } from '@/components/map/LocationNode';
import { useGameStore } from '@/store/useGameStore';
import { useEffect, useState } from 'react';
import Cookies from 'js-cookie';

interface Scenario {
  id: string;
  slug: string;
  title: string;
  order: number;
  is_locked: boolean;
  progress: {
    theory_passed: boolean;
    quiz_passed: boolean;
    task_passed: boolean;
    best_quiz_score: number;
  };
}

const scenarioCoordinates = [
  { x: 26, y: 20, image: '/images/bgs/spodek-crop.png', imageOffsetX: '0px', imageOffsetY: '12px', imageWidth: '32vh' },
  { x: 63, y: 45, image: '/images/bgs/kopalnia-crop.png', imageOffsetX: '-8px', imageOffsetY: '10px', imageWidth: '28vh' },
  { x: 75, y: 70, image: '/images/bgs/market-crop.png', imageOffsetX: '6px', imageOffsetY: '14px', imageWidth: '36vh' },
  { x: 40, y: 80, image: '/images/spodek-crop.jpg', imageOffsetX: '0px', imageOffsetY: '12px', imageWidth: '30vh' },
  { x: 80, y: 20, image: '/images/market-crop.jpg', imageOffsetX: '0px', imageOffsetY: '12px', imageWidth: '30vh' },
];

export default function MapPage() {
  const { playerLevel } = useGameStore();

  const [isMounted, setIsMounted] = useState(false);
  const [scenarios, setScenarios] = useState<Scenario[]>([]);

  useEffect(() => {
    setIsMounted(true);
    const fetchScenarios = async () => {
      try {
        const token = Cookies.get('access_token');
        const res = await fetch('http://localhost:8000/api/scenarios', {
          headers: token ? { Authorization: `Bearer ${token}` } : {},
        });
        if (res.ok) {
          const data = await res.json();
          // Sort by order just in case the backend doesn't
          data.sort((a: Scenario, b: Scenario) => a.order - b.order);
          setScenarios(data);
        }
      } catch (e) {
        console.error('Failed to fetch scenarios', e);
      }
    };
    fetchScenarios();
  }, []);

  if (!isMounted) return null;

  return (
    <div
      className='w-full h-screen flex items-center justify-center overflow-hidden relative'>
      <div className='relative bg-[red] w-full h-[100vh] overflow-hidden hide-scrollbar'>
        <div className='relative w-full h-[100vh] border-white shadow-2xl rounded-xl bg-sky-200 hide-scrollbar'>
          <div
            id="main-map"
            className='relative h-[100vh] w-[100vw] sm:w-full bg-cover bg-no-repeat bg-center'
            style={{
              backgroundImage: "url('/images/map.jpg')",
              backgroundColor: '#86efac',
            }}>
            {scenarios.map((scenario, index) => {
              const isUnlocked = !scenario.is_locked;

              // Current scenario is the highest ordered unlocked one
              const isCurrent =
                isUnlocked &&
                (index === scenarios.length - 1 || scenarios[index + 1]?.is_locked);

              const cfg = scenarioCoordinates[index] || { x: 50, y: 50 };

              const location = {
                id: scenario.id,
                slug: scenario.slug,
                name: scenario.title,
                x: cfg.x,
                y: cfg.y,
                image: cfg.image,
                imageOffsetX: cfg.imageOffsetX,
                imageOffsetY: cfg.imageOffsetY,
                imageWidth: cfg.imageWidth,
              };

              return (
                <LocationNode

                  key={scenario.id}
                  location={location}
                  isUnlocked={!scenario.is_locked}
                  isCurrent={isCurrent}
                />
              );
            })}
          </div>
        </div>
      </div>
    </div>

  );
}
