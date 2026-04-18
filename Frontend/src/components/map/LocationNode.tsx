import { Lock, Play } from 'lucide-react';
import Link from 'next/link';

export const LocationNode = ({
	location,
	isUnlocked,
	isCurrent,
}: {
	location: { x: number; y: number; name: string; slug: string; id: string };
	isUnlocked: boolean;
	isCurrent: boolean;
}) => {
	const baseStyle =
		'absolute w-10 h-10 -ml-5 -mt-5 rounded-full border-4 flex items-center justify-center transition-transform duration-200 z-10';
	const lockedStyle =
		'bg-gray-400 border-gray-600 opacity-80 cursor-not-allowed';
	const unlockedStyle =
		'bg-red-500 border-white hover:scale-125 hover:bg-red-400 shadow-[0_0_15px_rgba(239,68,68,0.7)] cursor-pointer';
	const currentStyle =
		'bg-yellow-400 border-white animate-bounce hover:scale-110 shadow-[0_0_20px_rgba(250,204,21,0.8)] cursor-pointer';

	const nodeClass = `${baseStyle} ${!isUnlocked ? lockedStyle : isCurrent ? currentStyle : unlockedStyle}`;

	const NodeContent = (
		<div
			className={nodeClass}
			style={{ left: `${location.x}%`, top: `${location.y}%` }}
			title={location.name}>
			{!isUnlocked && <Lock size={16} className='text-gray-700' />}
			{isCurrent && <Play size={16} className='text-black ml-1' />}

			<div className='absolute top-12 whitespace-nowrap bg-black/75 text-white text-xs px-2 py-1 rounded font-mono pointer-events-none'>
				{location.name}
			</div>
		</div>
	);

	if (isUnlocked) {
		return <Link href={`/location/${location.slug}`}>{NodeContent}</Link>;
	}

	return NodeContent;
};
