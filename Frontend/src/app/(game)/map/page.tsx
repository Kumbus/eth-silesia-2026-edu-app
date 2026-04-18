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
	{ x: 18, y: 42 },
	{ x: 63, y: 45 },
	{ x: 75, y: 70 },
	{ x: 40, y: 80 },
	{ x: 80, y: 20 },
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
						{scenarios.map((scenario, index) => {
							const isUnlocked = !scenario.is_locked;
							
							// Current scenario is the highest ordered unlocked one
							const isCurrent =
								isUnlocked &&
								(index === scenarios.length - 1 || scenarios[index + 1]?.is_locked);

							const coords = scenarioCoordinates[index] || { x: 50, y: 50 };

							const location = {
								id: scenario.id,
								slug: scenario.slug,
								name: scenario.title,
								x: coords.x,
								y: coords.y,
							};
							return (
								<LocationNode
									key={scenario.id}
									location={location}
									isUnlocked={scenario.is_locked}
									isCurrent={isCurrent}
								/>
							);
						}			)}					
					</div>
				</div>
			</div>
		</div>			
	
  );
}
