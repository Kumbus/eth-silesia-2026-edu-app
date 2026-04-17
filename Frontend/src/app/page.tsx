'use client';

import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useUserStore } from '@/store/useUserStore';

export default function RootPage() {
	const router = useRouter();
	const { isLoggedIn } = useUserStore();

	useEffect(() => {
		if (isLoggedIn) {
			router.replace('/map');
		} else {
			router.replace('/login');
		}
	}, [isLoggedIn, router]);

	return (
		<div className='h-screen w-full flex items-center justify-center bg-slate-900 text-white font-mono'>
			<div className='flex flex-col items-center gap-4'>
				<div className='w-12 h-12 border-4 border-blue-500 border-t-transparent rounded-full animate-spin'></div>
				<p className='animate-pulse'>Wczytywanie świata...</p>
			</div>
		</div>
	);
}
