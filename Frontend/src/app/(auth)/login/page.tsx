'use client';

import { useRouter } from 'next/navigation';
import { useUserStore } from '@/store/useUserStore';
import { LogIn } from 'lucide-react';
import Link from 'next/link';
import { useEffect, useState } from 'react';

export default function LoginPage() {
	const router = useRouter();
	const login = useUserStore((state) => state.login);

	const handleOAuthLogin = () => {
		login('Gracz1337');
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
							Witaj ponownie!
						</h1>
						<p className='text-slate-500 font-medium'>
							Zaloguj się, aby kontynuować przygodę.
						</p>
					</div>

					<div className='space-y-4'>
						<button
							onClick={handleOAuthLogin}
							className='w-full flex items-center justify-center gap-3 bg-slate-900 hover:bg-slate-800 text-white py-4 rounded-2xl font-bold transition-all active:scale-95 shadow-xl'>
							<LogIn size={20} />
							Kontynuuj przez Google
						</button>

						<button
							onClick={handleOAuthLogin}
							className='w-full flex items-center justify-center gap-3 bg-blue-600 hover:bg-blue-500 text-white py-4 rounded-2xl font-bold transition-all active:scale-95 shadow-xl'>
							Kontynuuj przez Discord
						</button>
					</div>

					<p className='mt-8 text-sm text-slate-500 font-medium'>
						Nie masz konta?{' '}
						<Link
							href='/register'
							className='text-blue-600 font-bold hover:underline'>
							Zarejestruj się
						</Link>
					</p>
				</div>
			</main>
		</div>
	);
}
