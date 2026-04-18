'use client';

import { useRouter } from 'next/navigation';
import { useUserStore } from '@/store/useUserStore';
import { LogIn } from 'lucide-react';
import Link from 'next/link';
import { useEffect, useState } from 'react';
import { GoogleLogin } from '@react-oauth/google';

export default function LoginPage() {
	const router = useRouter();
	const login = useUserStore((state) => state.login);
	const [isLoading, setIsLoading] = useState(false);
	const [showGoogle, setShowGoogle] = useState(false);

	// Delay rendering GoogleLogin to avoid FedCM "Only one navigator.credentials.get request may be outstanding" error
	useEffect(() => {
		// Aggressively clear any possible hanging requests from browser's FedCM
		try {
			if (typeof window !== 'undefined' && (window as any).google) {
				(window as any).google.accounts.id.cancel();
			}
		} catch (e) {}

		const timer = setTimeout(() => {
			setShowGoogle(true);
		}, 1000);
		return () => clearTimeout(timer);
	}, []);

	const handleGoogleSuccess = async (credentialResponse: any) => {
		try {
			setIsLoading(true);
			const res = await fetch('http://localhost:8000/api/auth/google/token', {
				method: 'POST',
				headers: { 'Content-Type': 'application/json' },
				body: JSON.stringify({ id_token: credentialResponse.credential }),
			});
			
			if (!res.ok) {
				throw new Error('Login failed');
			}
			
			const data = await res.json();
			
			let username = 'Gracz';
			let xp = 0
			let level = 1
			try {
				const userRes = await fetch('http://localhost:8000/api/users/me', {
					headers: { Authorization: `Bearer ${data.access_token}` },
				});
				if (userRes.ok) {
					const userData = await userRes.json();
					if (userData.full_name || userData.username) {
						username = userData.full_name || userData.username;
					}
					if (userData.xp) {
						xp = userData.xp;
					}
					if (userData.level) {
						level = userData.level;
					}
				}
			} catch (e) {
				console.error('Failed to fetch user profile', e);
			}

			login(username, data.access_token, data.refresh_token, xp, level);
			router.push('/map');
		} catch (error) {
			console.error('Google login error: ', error);
		} finally {
			setIsLoading(false);
		}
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
						<div className='w-full flex justify-center min-h-[40px]'>
							{!isLoading && showGoogle && (
								<GoogleLogin
									onSuccess={handleGoogleSuccess}
									onError={() => console.log('Google login error')}
									auto_select={false}
								/>
							)}
						</div>
{/* 
						<button
							// onClick={() => handleOAuthLogin('facebook')}
							disabled={isLoading}
							className='w-full flex items-center justify-center gap-3 bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white py-4 rounded-2xl font-bold transition-all active:scale-95 shadow-xl'>
							Kontynuuj przez Facebook
						</button> */}
					</div>

					{/* <p className='mt-8 text-sm text-slate-500 font-medium'>
						Nie masz konta?{' '}
						<Link
							href='/register'
							className='text-blue-600 font-bold hover:underline'>
							Zarejestruj się
						</Link>
					</p> */}
				</div>
			</main>
		</div>
	);
}
