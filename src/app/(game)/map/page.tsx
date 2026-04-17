'use client';

import { LocationNode } from '@/components/map/LocationNode';
import { useGameStore } from '@/store/useGameStore';
import { useEffect, useState } from 'react';

const mapLocations = [
	{ id: 'intro', name: 'Intro', x: 18, y: 42, requiredLevel: 1 },
	{
		id: 'transfers',
		name: 'Transfer i kryptoportfel',
		x: 63,
		y: 45,
		requiredLevel: 2,
	},
	{ id: 'defi', name: 'DeFi', x: 75, y: 70, requiredLevel: 3 },
];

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
				backgroundImage: "url('/images/bg.jpg')",
				backgroundSize: 'cover',
				backgroundPosition: 'center',
				backgroundColor: '#86efac',
			}}>
			<div className='relative w-full max-w-5xl h-[80vh] overflow-hidden border-4 border-white shadow-2xl rounded-xl bg-sky-200 hide-scrollbar'>
				<div className='relative w-full max-w-5xl h-[80vh] border-4 border-white shadow-2xl rounded-xl bg-sky-200 hide-scrollbar'>
					<div
						className='relative w-[1200px] h-[800px] sm:w-full sm:h-auto sm:aspect-[4/3] bg-cover bg-no-repeat bg-center'
						style={{
							backgroundImage: "url('/images/map.jpg')",
							backgroundColor: '#86efac',
						}}>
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
					</div>
				</div>
			</div>
		</div>
	);
}
