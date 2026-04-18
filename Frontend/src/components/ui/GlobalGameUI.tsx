'use client';

import { Coins, Map, Settings, Smartphone, Star, User } from 'lucide-react';
import { useSmartphoneStore } from '@/store/useSmartphoneStore';
import CharacterDialog from '@/components/character/CharacterDialog';
import SmartphoneModal from '../smartphone/SmartphoneModal';
import Link from 'next/link';
import { useUserStore } from '@/store/useUserStore';
import { useRouter } from 'next/navigation';
import { useEffect, useState } from 'react';

export default function GlobalGameUI() {
	const router = useRouter();
	const { togglePhone } = useSmartphoneStore();
	const { xp, balance, level, username, isLoggedIn, logout, setUserData } = useUserStore();

	const [mounted, setMounted] = useState(false);

	useEffect(() => {
		setMounted(true);
		
		const fetchUserDataAndBalance = async () => {
			if (!isLoggedIn) return;
			try {
				const Cookies = (await import('js-cookie')).default;
				const token = Cookies.get('access_token');
				const headers: Record<string, string> = token ? { Authorization: `Bearer ${token}` } : {};

				// Synchronizuj profil usera (xp, level itp.)
				try {
					const userRes = await fetch('http://localhost:8000/api/users/me', { headers });
					if (userRes.ok) {
						const userData = await userRes.json();
						const updatePayload: any = {};
						if (userData.xp !== undefined) updatePayload.xp = userData.xp;
						if (userData.level !== undefined) updatePayload.level = userData.level;
						if (userData.username) updatePayload.username = userData.username;
						if (Object.keys(updatePayload).length > 0) {
							setUserData(updatePayload);
						}
					}
				} catch (e) {
					console.error('Błąd pobierania /api/users/me', e);
				}

				// Synchronizuj dokładny stan portfela tak jak w CryptoWallet
				try {
					const balRes = await fetch('http://localhost:8000/api/users/me/balance', { headers });
					if (balRes.ok) {
						const balData = await balRes.json();
						if (Array.isArray(balData) && balData.length > 0) {
							const fetchedBalance = parseFloat(balData[0].amount);
							if (!isNaN(fetchedBalance)) {
								setUserData({ balance: fetchedBalance });
							}
						}
					}
				} catch (e) {
					console.error('Błąd pobierania /api/users/me/balance', e);
				}
			} catch (e) {
				console.error('Błąd inicjalizowania auth', e);
			}
		};

		fetchUserDataAndBalance();
	// eslint-disable-next-line react-hooks/exhaustive-deps
	}, [isLoggedIn]);

	useEffect(() => {
		if (!isLoggedIn) return;
		
		const refreshSession = async () => {
			try {
				const res = await fetch('http://localhost:8000/api/auth/refresh', {
					method: 'POST',
					credentials: 'include',
				});
				if (res.ok) {
					const data = await res.json();
					if (data.access_token) {
						const Cookies = (await import('js-cookie')).default;
						Cookies.set('access_token', data.access_token, { expires: 7 });
					}
				}
			} catch (e) {
				console.error('Błąd odświeżania sesji:', e);
			}
		};

		// Odświeżaj token co 10 minut
		const interval = setInterval(refreshSession, 10 * 60 * 1000);
		
		return () => clearInterval(interval);
	}, [isLoggedIn]);

	if (!mounted) return null;

	const handleLogout = () => {
		logout();
		router.replace('/login');
	};

	return (
		<>
			<button
				onClick={togglePhone}
				className='fixed top-4 right-4 z-[80] w-14 h-14 bg-slate-800 text-white rounded-full flex items-center justify-center shadow-xl hover:scale-110 hover:bg-slate-700 active:scale-95 transition-all border-4 border-slate-600'
				title='Otwórz wirtualny smartfon'>
				<Smartphone size={24} />
			</button>
			<Link
				href='/map'
				className='fixed top-20 right-4 z-[80] w-14 h-14 bg-slate-800 text-white rounded-full flex items-center justify-center shadow-xl hover:scale-110 hover:bg-slate-700 active:scale-95 transition-all border-4 border-slate-600'
				title='Otwórz mapę'>
				<Map size={24} />
			</Link>

			<SmartphoneModal />
			<CharacterDialog />
			{isLoggedIn && (
				<div className='fixed top-4 left-4 z-[80] flex items-center gap-4'>
					<div className='flex items-center gap-3 bg-white/90 backdrop-blur-md p-2 pr-4 rounded-2xl shadow-lg border-2 border-slate-100'>
						<div className='w-10 h-10 bg-gradient-to-br from-blue-400 to-blue-600 rounded-xl flex items-center justify-center text-white font-bold shadow-inner'>
							<User size={20} />
						</div>
						<div className='flex flex-col'>
							<span className='text-xs font-bold text-slate-400 uppercase tracking-wider'>
								{username} (Lvl {level})
							</span>
							<div className='flex items-center gap-3'>
								<span className='flex items-center gap-1 text-sm font-bold text-amber-500'>
									<Star size={14} className='fill-amber-500' /> {xp} XP
								</span>
								<span className='flex items-center gap-1 text-sm font-bold text-slate-700'>
									<Coins size={14} className='text-emerald-500' /> {balance} ETH
								</span>
							</div>
						</div>
					</div>
					<div
						onClick={handleLogout}
						className='cursor-pointer w-10 h-10 bg-gradient-to-br from-blue-400 to-blue-600 rounded-xl flex items-center justify-center text-white font-bold shadow-inner'>
						<Settings size={20} />
					</div>
				</div>
			)}
		</>
	);
}
