'use client';

import { useSmartphoneStore } from '@/store/useSmartphoneStore';
import { useUserStore } from '@/store/useUserStore';
import {
	ArrowDownToLine,
	ArrowRightLeft,
	ChevronLeft,
	Send
} from 'lucide-react';
import { useEffect, useState } from 'react';
import Cookies from 'js-cookie';

export default function WalletApp() {
	// Lokalne zarządzanie widokiem wewnątrz aplikacji
	const [view, setView] = useState<'home' | 'send'>('home');
	const [addressInput, setAddressInput] = useState('');

	// Akcja wywoływana, gdy zadanie zostaje ukończone
	const { completeTask } = useSmartphoneStore();

	const { balance, modifyBalance } = useUserStore();

	const SEND_AMOUNT = 0.01;

	useEffect(() => {
		const fetchBalance = async () => {
			try {
				const token = Cookies.get('access_token');
				const res = await fetch('http://localhost:8000/api/users/me/balance', {
					headers: token ? { Authorization: `Bearer ${token}` } : undefined,
				});
				if (res.ok) {
					const data = await res.json();
					if (Array.isArray(data) && data.length > 0) {
						// Parsujemy potężnego stringa na liczbę
						const fetchedBalance = parseFloat(data[0].amount);
						
						// Używamy modifyBalance tak, by docelowy balans wynosił dokładnie tyle, co z serwera.
						// modifyBalance kalkuluje (state.balance + amount), dlatego przekazujemy różnicę:
						if (!isNaN(fetchedBalance)) {
							const difference = fetchedBalance - balance;
							if (difference !== 0) {
								modifyBalance(difference);
							}
						}
					}
				}
			} catch (e) {
				console.error('Błąd pobierania salda z serwera:', e);
			}
		};

		fetchBalance();
	// eslint-disable-next-line react-hooks/exhaustive-deps
	}, []);

	const handleSend = () => {
		// Sprawdzamy czy adres jest długi i czy gracz ma wystarczająco środków
		if (addressInput.length > 5 && balance >= SEND_AMOUNT) {
			completeTask();
		}
	};

	return (
		<div className='flex-1 bg-white w-full h-full flex flex-col pt-8 text-slate-800 relative font-sans'>
			{/* HEADER META MASKA */}
			<div className='px-4 py-3 flex items-center justify-between border-b border-slate-100 bg-slate-50'>
				{view === 'send' ? (
					<button
						onClick={() => setView('home')}
						className='text-blue-500 font-bold p-1'>
						<ChevronLeft size={24} />
					</button>
				) : (
					<div className='w-8 h-8 rounded-full bg-gradient-to-tr from-blue-400 to-emerald-400 border-2 border-white shadow-sm'></div>
				)}
				<div className='text-center flex-1'>
					<p className='text-[10px] text-slate-500 font-bold uppercase tracking-wider'>
						Sieć
					</p>
					<p className='text-sm font-bold flex items-center justify-center gap-1'>
						<span className='w-2 h-2 rounded-full bg-green-500'></span> Ethereum
						Mainnet
					</p>
				</div>
				<div className='w-8'></div> {/* Spacer dla wyśrodkowania */}
			</div>

			{/* WIDOK GŁÓWNY (HOME) */}
			{view === 'home' && (
				<div className='flex-1 overflow-y-auto pb-8'>
					<div className='flex flex-col items-center py-6 border-b border-slate-100'>
						<div className='bg-orange-100 text-orange-800 px-3 py-1 rounded-full text-xs font-bold mb-4 flex items-center gap-1'>
							Konto 1 <span className='text-orange-400'>0x71...3fA2</span>
						</div>
						<h1 className='text-4xl font-light mb-1'>
							{balance} <span className='text-xl font-bold'>ETH</span>
						</h1>
						<p className='text-slate-500 font-medium mb-6'>
							{(balance * 450.2).toFixed(2)} USD
						</p>

						{/* Przyciski Akcji */}
						<div className='flex gap-4'>
							<button className='flex flex-col items-center gap-2 group'>
								<div className='w-12 h-12 rounded-full bg-blue-500 text-white flex items-center justify-center group-hover:bg-blue-600 transition-colors'>
									<ArrowDownToLine size={20} />
								</div>
								<span className='text-xs font-bold text-blue-500'>Odbierz</span>
							</button>

							<button
								onClick={() => setView('send')}
								className='flex flex-col items-center gap-2 group'>
								<div className='w-12 h-12 rounded-full bg-blue-500 text-white flex items-center justify-center group-hover:bg-blue-600 transition-colors shadow-md shadow-blue-200'>
									<Send size={20} className='-ml-1' />
								</div>
								<span className='text-xs font-bold text-blue-500'>Wyślij</span>
							</button>

							<button className='flex flex-col items-center gap-2 group'>
								<div className='w-12 h-12 rounded-full bg-blue-500 text-white flex items-center justify-center group-hover:bg-blue-600 transition-colors'>
									<ArrowRightLeft size={20} />
								</div>
								<span className='text-xs font-bold text-blue-500'>Swap</span>
							</button>
						</div>
					</div>

					{/* Zakładki (Tokens / Activity) */}
					<div className='flex border-b border-slate-100'>
						<div className='flex-1 text-center py-3 border-b-2 border-blue-500 text-blue-500 font-bold text-sm'>
							Tokeny
						</div>
						<div className='flex-1 text-center py-3 text-slate-500 font-bold text-sm'>
							Aktywność
						</div>
					</div>

					{/* Lista Tokenów */}
					<div className='p-4 space-y-4'>
						<div className='flex items-center justify-between'>
							<div className='flex items-center gap-3'>
								<div className='w-10 h-10 bg-slate-800 rounded-full flex items-center justify-center text-white font-bold text-xs'>
									ETH
								</div>
								<div>
									<p className='font-bold text-sm'>Ethereum</p>
									<p className='text-xs text-slate-500'>0.15 ETH</p>
								</div>
							</div>
							<p className='font-bold text-sm'>$ 450.20</p>
						</div>
					</div>
				</div>
			)}

			{/* WIDOK WYSYŁANIA ZADANIA (SEND) */}
			{view === 'send' && (
				<div className='flex-1 flex flex-col p-4 animate-in slide-in-from-right-8 duration-200'>
					<h2 className='text-xl font-bold mb-6'>Wyślij do</h2>

					<div className='mb-6'>
						<label className='text-xs font-bold text-slate-500 uppercase tracking-wider mb-2 block'>
							Adres odbiorcy
						</label>
						<input
							type='text'
							placeholder='Wklej adres (np. 0x...)'
							value={addressInput}
							onChange={(e) => setAddressInput(e.target.value)}
							className='w-full border-2 border-slate-200 rounded-xl p-3 focus:border-blue-500 focus:outline-none font-mono text-sm'
						/>
						{addressInput.length > 0 && addressInput.length < 6 && (
							<p className='text-red-500 text-xs mt-2 font-medium'>
								Wprowadź prawidłowy adres w ramach testu.
							</p>
						)}
					</div>

					<div className='mb-8'>
						<label className='text-xs font-bold text-slate-500 uppercase tracking-wider mb-2 block'>
							Kwota
						</label>
						<div className='relative'>
							<input
								type='number'
								disabled
								value={SEND_AMOUNT}
								className='w-full border-2 border-slate-200 rounded-xl p-3 text-2xl font-bold focus:border-blue-500 focus:outline-none'
							/>
							<span className='absolute right-4 top-1/2 -translate-y-1/2 font-bold text-slate-400'>
								ETH
							</span>
						</div>
						<p className='text-slate-500 text-xs mt-2 font-medium text-right'>
							Dostępne: {balance} ETH
						</p>
					</div>

					<div className='mt-auto'>
						<button
							onClick={handleSend}
							disabled={addressInput.length < 6}
							className='w-full bg-blue-500 disabled:bg-slate-300 disabled:text-slate-500 hover:bg-blue-600 text-white font-bold py-4 rounded-full flex items-center justify-center gap-2 transition-colors'>
							Potwierdź transakcję
						</button>
					</div>
				</div>
			)}
		</div>
	);
}
