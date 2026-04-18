'use client';

import { usePathname } from 'next/navigation';
import MapBackdrop from '@/components/shared/MapBackdrop';

export default function GlobalMapBackground() {
  const pathname = usePathname() ?? '';
  const showNodes = !pathname.startsWith('/location'); // hide nodes on location pages and their subroutes

  // Determine per-location background (3 backgrounds in public/images/bgs)
  const segments = pathname.split('/').filter(Boolean);
  let backgroundImage = '/images/map-final.png';

  if (segments[0] === 'location' && segments[1]) {
    const id = segments[1];
    if (id === 'intro') backgroundImage = '/images/bgs/classroom.jpg';
    else if (id === 'transfers') backgroundImage = '/images/bgs/market.jpg';
    else if (id === 'defi') backgroundImage = '/images/bgs/mine.webp';
  }

  return <MapBackdrop dim={0.0} showNodes={showNodes} backgroundImage={backgroundImage} />;
}
