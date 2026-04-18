'use client';

import { useEffect, useState } from 'react';
import { createPortal } from 'react-dom';
import { usePathname } from 'next/navigation';
import { LocationNode } from '@/components/map/LocationNode';
import { mapLocations } from '@/components/map/mapLocations';
import { useGameStore } from '@/store/useGameStore';

export default function MapBackdrop({ dim = 0.6, showNodes = false, backgroundImage, }: { dim?: number; showNodes?: boolean; backgroundImage?: string }) {
  const { playerLevel } = useGameStore();
  const [isMounted, setIsMounted] = useState(false);
  const [portalRoot, setPortalRoot] = useState<HTMLElement | null>(null);

  useEffect(() => {
    setIsMounted(true);

    // Prefer injecting nodes into the main map element so percentage positions/sizes are relative to the map.
    const mapEl = document.getElementById('main-map');

    let root: HTMLElement | null = document.getElementById('map-nodes-root');
    if (!root) {
      root = document.createElement('div');
      root.id = 'map-nodes-root';
      // If main map exists, append inside it so node percentages match the map size. Otherwise append to body.
      if (mapEl) {
        root.style.position = 'absolute';
        root.style.inset = '0px';
        root.style.pointerEvents = 'auto';
        mapEl.appendChild(root);
      } else {
        document.body.appendChild(root);
      }
    }
    setPortalRoot(root);

    return () => {
      // keep the root to avoid re-creating it on every mount/unmount
    };
  }, []);

  if (!isMounted) return null;

  const pathname = usePathname();
  const hideOnAuth = pathname === '/login' || pathname === '/register';
  const canShowNodes = showNodes && portalRoot && !hideOnAuth;

  const nodesLayer = canShowNodes
    ? createPortal(
        <div className="fixed inset-0 z-50 pointer-events-auto">
          {mapLocations.map((location) => {
            const isUnlocked = playerLevel >= location.requiredLevel;
            const isCurrent = playerLevel === location.requiredLevel;
            return (
              <LocationNode
                key={location.id}
                location={location}
                isUnlocked={isUnlocked}
                isCurrent={isCurrent}
              />
            );
          })}
        </div>,
        portalRoot
      )
    : null;

  return (
    <>
          {/* Background + overlay behind page content (placed behind via negative z-index) */}
      <div className="fixed inset-0 -z-20 pointer-events-none">
        <div
          className="absolute inset-0 w-full h-full overflow-hidden pointer-events-none z-0"
          style={{
            backgroundImage: `url('${backgroundImage ?? '/images/map-final.png'}')`,
            backgroundSize: 'cover',
            backgroundPosition: 'center',
          }}
        />

        {dim > 0 && (
          <div
            className="absolute inset-0 pointer-events-none -z-10"
            style={{ backgroundColor: `rgba(2,6,23,${dim})` }}
          />
        )}
      </div>

      {/* Nodes are portaled to body so they can sit above page content */}
      {nodesLayer}
    </>
  );
}
