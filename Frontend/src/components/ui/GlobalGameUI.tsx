'use client';

import { Coins, Star, User } from 'lucide-react';
import { useSmartphoneStore } from '@/store/useSmartphoneStore';
import CharacterDialog from '@/components/character/CharacterDialog';
import SmartphoneModal from '../smartphone/SmartphoneModal';
import Link from 'next/link';
import { useUserStore } from '@/store/useUserStore';

export default function GlobalGameUI() {
	const { togglePhone } = useSmartphoneStore();
	const { xp, balance, level, username, isLoggedIn } = useUserStore();

	return (
		<>
			<button
				onClick={togglePhone}
				className='fixed top-4 right-4 z-[80] p-2 bg-transparent text-white flex items-center justify-center hover:scale-110 active:scale-95 transition-transform'
				title='Otwórz wirtualny smartfon'>
				<img src="/images/icons/phone.svg" alt="Telefon" className="w-12 h-12" />
			</button>
			<Link
				href='/map'
				className='fixed top-20 right-4 z-[80] p-2 bg-transparent text-white flex items-center justify-center hover:scale-110 active:scale-95 transition-transform'
				title='Otwórz mapę'>
				<img src="/images/icons/map.svg" alt="Mapa" className="w-12 h-12" />
			</Link>

			<SmartphoneModal />
			<CharacterDialog />
			{isLoggedIn && (
				<div className='fixed top-4 left-4 z-[80] flex items-center gap-3 bg-white/90 backdrop-blur-md p-2 pr-4 rounded-2xl shadow-lg border-2 border-slate-100'>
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
			)}
		</>
	);
}
