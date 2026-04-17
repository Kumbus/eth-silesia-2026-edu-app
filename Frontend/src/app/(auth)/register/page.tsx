'use client';

import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useUserStore } from '@/store/useUserStore';
import { UserPlus } from 'lucide-react';
import { useEffect, useState } from 'react';

export default function RegisterPage() {
	const router = useRouter();
	const login = useUserStore((state) => state.login);

	const handleOAuthRegister = () => {
		login('NowyGracz');
		router.push('/map');
	};

	return (
		<div className='relative min-h-screen w-full flex items-center justify-center overflow-hidden'>
			<div
				className='absolute inset-0 bg-cover bg-center scale-110 blur-xl brightness-50'
				style={{ backgroundImage: "url('/images/map.jpg')" }}
			/>

			<main className='relative z-10 w-full max-w-md p-4'>
				<div className='bg-white/80 backdrop-blur-md rounded-3xl shadow-2xl border border-white/20 p-8 md:p-12 text-center'>
					<div className='mb-8'>
						<h1 className='text-3xl font-black text-slate-800 tracking-tight mb-2'>
							Stwórz konto
						</h1>
						<p className='text-slate-500 font-medium'>
							Dołącz do kopalni wiedzy Ethereum.
						</p>
					</div>

					<div className='space-y-4'>
						<button
							onClick={handleOAuthRegister}
							className='w-full flex items-center justify-center gap-3 bg-slate-900 hover:bg-slate-800 text-white py-4 rounded-2xl font-bold transition-all active:scale-95 shadow-xl'>
							<UserPlus size={20} />
							Zarejestruj przez Google
						</button>
					</div>

					<div className='mt-8 pt-6 border-t border-slate-200'>
						<p className='text-sm text-slate-500 font-medium'>
							Masz już konto?{' '}
							<Link
								href='/login'
								className='text-blue-600 font-bold hover:underline'>
								Zaloguj się
							</Link>
						</p>
					</div>
				</div>
			</main>
		</div>
	);
}
