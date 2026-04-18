'use client';

import { useSmartphoneStore } from '@/store/useSmartphoneStore';
import { useUserStore } from '@/store/useUserStore';
import {
	ArrowDownToLine,
	ArrowRightLeft,
	ChevronLeft,
	Clipboard,
	Send
} from 'lucide-react';
import { useEffect, useState, useMemo } from 'react';
import Cookies from 'js-cookie';
import { useBalances } from '@/hooks/useBalances';
import { useCoinList } from '@/hooks/useCoinList';
<<<<<<< HEAD
import NumberDisplay from '@/components/ui/NumberDisplay';
=======
import TransactionSuccess from '@/components/ui/TransactionSuccess';
import { useDialogStore } from '@/store/useDialogStore';
>>>>>>> 1f1f754126b9287743e8ff151053a3883d063750

export default function WalletApp() {
	const [view, setView] = useState<'home' | 'send' | 'success-transfer'>('home');
	const [addressInput, setAddressInput] = useState('');
	const [lastTxAmount, setLastTxAmount] = useState('0');

	const { balances, loading: balancesLoading } = useBalances();
	const { coins } = useCoinList();
	const { completeTask, scenarioId } = useSmartphoneStore();
	const { balance: globalUsdcBalance } = useUserStore(); // Still useful for reference but not for main ETH display
	const { showDialog } = useDialogStore();

	const SEND_AMOUNT = 0.01;

	// Jaki order ma aktualny scenariusz (null = nieznany, ładowanie)
	const [scenarioOrder, setScenarioOrder] = useState<number | null>(null);

	// Onboarding state for Scenario 1
	const [onboardingStep, setOnboardingStep] = useState<'idle' | 'seed' | 'verify' | 'finished'>('idle');
	const [generatedSeed, setGeneratedSeed] = useState<string[]>([]);
	const [userInput, setUserInput] = useState<string[]>(Array(6).fill(''));
	const [onboardingError, setOnboardingError] = useState<string | null>(null);

	const WORD_POOL = [
		'apple', 'banana', 'cherry', 'dragon', 'eagle', 'forest', 'ghost', 'honey', 'island', 'jungle',
		'kite', 'lemon', 'mountain', 'night', 'ocean', 'planet', 'queen', 'river', 'stone', 'tiger',
		'universe', 'valley', 'winter', 'xenon', 'yellow', 'zebra', 'anchor', 'bridge', 'castle', 'desert',
		'energy', 'flower', 'garden', 'harbor', 'icicle', 'jacket', 'knight', 'lantern', 'meteor', 'nebula'
	];
	// Identify ETH data
	const ethCoin = useMemo(() => coins.find(c => c.symbol === 'ETH'), [coins]);
	const ethBalance = useMemo(() => {
		if (!ethCoin) return 0;
		return balances[ethCoin.id] || 0;
	}, [balances, ethCoin]);

	const ethUsdValue = useMemo(() => {
		if (!ethCoin) return 0;
		return ethBalance * Number(ethCoin.price || 0);
	}, [ethBalance, ethCoin]);

	// Pobierz order scenariusza żeby wiedzieć który tryb walidacji zastosować
	useEffect(() => {
		if (!scenarioId) return;
		const fetchOrder = async () => {
			try {
				const token = Cookies.get('access_token');
				const res = await fetch(`http://localhost:8000/api/scenarios/${scenarioId}`, {
					headers: token ? { Authorization: `Bearer ${token}` } : undefined,
				});
				if (res.ok) {
					const data = await res.json();
					if (data.order !== undefined) {
						setScenarioOrder(data.order);
					}
				}
			} catch (e) {
				console.error('Błąd pobierania scenariusza:', e);
			}
		};
		fetchOrder();
	}, [scenarioId]);

	// --- MODUŁ 1: Tworzenie portfela (Onboarding) ---
	const startOnboarding = () => {
		const shuffled = [...WORD_POOL].sort(() => 0.5 - Math.random());
		const seed = shuffled.slice(0, 6);
		setGeneratedSeed(seed);
		setOnboardingStep('seed');
		setOnboardingError(null);
	};

	const handleVerifyWallet = () => {
		const isValid = userInput.every((word, index) => word.toLowerCase().trim() === generatedSeed[index].toLowerCase());
		if (isValid) {
			setOnboardingStep('finished');
			completeTask();
		} else {
			setOnboardingError('Błędne słowa. Spróbuj ponownie.');
		}
	};

	// --- MODUŁ 2: transfer z adresem ze schowka ---
	const handlePasteFromClipboard = async () => {
		try {
			const text = await navigator.clipboard.readText();
			setAddressInput(text);
		} catch (e) {
			console.error('Brak dostępu do schowka:', e);
		}
	};

	const handleSend = () => {
		if (addressInput.length > 5 && ethBalance >= SEND_AMOUNT) {
			setLastTxAmount(SEND_AMOUNT.toString());
			setView('success-transfer');
			completeTask();
		}
	};

	return (
		<div className='flex-1 bg-white w-full h-full flex flex-col pt-8 text-slate-800 relative font-sans overflow-hidden'>
			{/* HEADER META MASKA */}
			<div className='px-4 py-3 flex items-center justify-between border-b border-slate-100 bg-slate-50'>
				{view === 'send' || (scenarioOrder === 1 && onboardingStep !== 'idle' && onboardingStep !== 'finished') ? (
					<button
						onClick={() => {
							if (view === 'send') setView('home');
							else if (onboardingStep === 'seed') setOnboardingStep('idle');
							else if (onboardingStep === 'verify') setOnboardingStep('seed');
						}}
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

			{/* ONBOARDING (Scenario 1) */}
			{scenarioOrder === 1 && onboardingStep !== 'finished' && (
				<div className='flex-1 flex flex-col p-6 animate-in fade-in slide-in-from-bottom-4 duration-500 bg-white'>
					{onboardingStep === 'idle' && (
						<div className='flex-1 flex flex-col items-center justify-center text-center space-y-8'>
							<div className='w-24 h-24 bg-blue-100 rounded-3xl flex items-center justify-center text-blue-600 transform rotate-12 shadow-lg'>
								<Send size={48} className='rotate-45' />
							</div>
							<div className='space-y-4'>
								<h2 className='text-2xl font-extrabold text-slate-800 tracking-tight'>Witaj w Web3!</h2>
								<p className='text-slate-500 text-sm leading-relaxed px-4'>
									Aby bezpiecznie przechowywać swoje cyfrowe aktywa, musisz utworzyć nowy portfel.
								</p>
							</div>
							<button
								onClick={startOnboarding}
								className='w-full bg-blue-600 text-white font-bold py-5 rounded-3xl hover:bg-blue-700 transition-all shadow-[0_8px_0_rgb(37,99,235)] active:translate-y-2 active:shadow-none'>
								Utwórz portfel
							</button>
						</div>
					)}

					{onboardingStep === 'seed' && (
						<div className='flex-1 flex flex-col space-y-6'>
							<div className='space-y-2'>
								<h2 className='text-xl font-bold'>Twoja fraza Seed</h2>
								<p className='text-xs text-slate-500'>Zapisz te 6 słów w bezpiecznym miejscu. Nigdy nie udostępniaj ich nikomu.</p>
							</div>

							<div className='grid grid-cols-2 gap-3 pb-4'>
								{generatedSeed.map((word, idx) => (
									<div key={idx} className='bg-slate-50 border-2 border-slate-100 p-3 rounded-2xl flex items-center gap-2'>
										<span className='text-[10px] font-bold text-slate-400'>{idx + 1}</span>
										<span className='font-mono text-sm font-bold text-slate-700'>{word}</span>
									</div>
								))}
							</div>

							<div className='bg-amber-50 border border-amber-100 p-4 rounded-2xl flex gap-3 items-start'>
								<div className='p-2 bg-amber-100 rounded-full text-amber-600'>
									<Clipboard size={16} />
								</div>
								<p className='text-[10px] text-amber-800 font-medium leading-normal'>
									Każdy kto posiada tę frazę, posiada Twoje pieniądze. Zapisz ją na kartce i schowaj w bezpiecznym miejscu.
								</p>
							</div>

							<button
								onClick={() => setOnboardingStep('verify')}
								className='mt-auto bg-blue-600 text-white font-bold py-4 rounded-3xl shadow-lg shadow-blue-200'>
								Zapisałem, przejdź dalej
							</button>
						</div>
					)}

					{onboardingStep === 'verify' && (
						<div className='flex-1 flex flex-col space-y-6'>
							<div className='space-y-2'>
								<h2 className='text-xl font-bold'>Potwierdź frazę</h2>
								<p className='text-xs text-slate-500'>Wpisz brakujące słowa, aby upewnić się, że poprawnie zapisałeś frazę seed.</p>
							</div>

							<div className='grid grid-cols-2 gap-3'>
								{Array.from({ length: 6 }).map((_, idx) => (
									<div key={idx} className='space-y-1'>
										<label className='text-[10px] font-bold text-slate-400 uppercase ml-1'>Słowo {idx + 1}</label>
										<input
											type='text'
											value={userInput[idx]}
											onChange={(e) => {
												const newIn = [...userInput];
												newIn[idx] = e.target.value;
												setUserInput(newIn);
											}}
											className='w-full bg-slate-50 border-2 border-slate-100 rounded-xl p-2 font-mono text-sm focus:border-blue-500 focus:outline-none transition-colors'
											placeholder='?'
										/>
									</div>
								))}
							</div>

							{onboardingError && (
								<p className='text-red-500 text-[10px] font-bold text-center bg-red-50 p-2 rounded-xl animate-shake'>
									⚠️ {onboardingError}
								</p>
							)}

							<button
								onClick={handleVerifyWallet}
								className='mt-auto bg-emerald-500 text-white font-bold py-4 rounded-3xl shadow-lg shadow-emerald-200'>
								Potwierdź portfel
							</button>
						</div>
					)}
				</div>
			)}

			{/* WIDOK GŁÓWNY (HOME) - Hidden during onboarding */}
			{view === 'home' && (scenarioOrder !== 1 || onboardingStep === 'finished') && (
				<div className='flex-1 overflow-y-auto pb-8'>
					<div className='flex flex-col items-center py-6 border-b border-slate-100'>
						<div className='bg-orange-100 text-orange-800 px-3 py-1 rounded-full text-xs font-bold mb-4 flex items-center gap-1'>
							Konto 1 <span className='text-orange-400'>0x71...3fA2</span>
						</div>
						<h1 className='text-4xl font-light mb-1'>
							<NumberDisplay value={ethBalance} /> <span className='text-xl font-bold text-slate-400'>ETH</span>
						</h1>
						<p className='text-slate-500 font-medium mb-6'>
							<NumberDisplay value={ethUsdValue} prefix="$" minFractionDigits={2} maxFractionDigits={2} /> USD
						</p>

						{/* Moduł 1 – informacja że trwa zaliczanie (only if somehow still here) */}
						{scenarioOrder === 1 && onboardingStep === 'finished' && (
							<div className='bg-emerald-50 border-2 border-emerald-200 rounded-xl px-4 py-2 text-emerald-700 text-sm font-semibold'>
								✅ Portfel utworzony pomyślnie!
							</div>
						)}

						{/* Przyciski Akcji */}
						<div className='flex gap-4 mt-4'>
							<button className='flex flex-col items-center gap-2 group'>
								<div className='w-12 h-12 rounded-full bg-blue-500 text-white flex items-center justify-center group-hover:bg-blue-600 transition-colors'>
									<ArrowDownToLine size={20} />
								</div>
								<span className='text-xs font-bold text-blue-500'>Odbierz</span>
							</button>

							{/* Moduł 2 + inne: przycisk Wyślij */}
							{scenarioOrder !== 1 && (
								<button
									onClick={() => setView('send')}
									className='flex flex-col items-center gap-2 group'>
									<div className='w-12 h-12 rounded-full bg-blue-500 text-white flex items-center justify-center group-hover:bg-blue-600 transition-colors shadow-md shadow-blue-200'>
										<Send size={20} className='-ml-1' />
									</div>
									<span className='text-xs font-bold text-blue-500'>Wyślij</span>
								</button>
							)}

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
						{Object.entries(balances).map(([coinId, amount]) => {
							const coin = coins.find(c => c.id === coinId);
							if (!coin || amount <= 0) return null;
							const usdVal = amount * Number(coin.price || 0);
							return (
								<div key={coinId} className='flex items-center justify-between group cursor-pointer'>
									<div className='flex items-center gap-3'>
										<div className='w-10 h-10 rounded-xl flex items-center justify-center text-white font-bold text-[10px] shadow-sm' style={{ backgroundColor: coin.color || '#64748b' }}>
											{coin.symbol.slice(0, 2)}
										</div>
										<div>
											<p className='font-bold text-sm text-slate-700'>{coin.name}</p>
											<p className='text-xs text-slate-500'><NumberDisplay value={amount} /> {coin.symbol}</p>
										</div>
									</div>
									<p className='font-bold text-sm text-slate-700'><NumberDisplay value={usdVal} prefix="$" minFractionDigits={2} maxFractionDigits={2} /></p>
								</div>
							);
						})}
					</div>
				</div>
			)}

			{/* WIDOK WYSYŁANIA (SEND) — Moduł 2+ */}
			{view === 'send' && (
				<div className='flex-1 flex flex-col p-4 animate-in slide-in-from-right-8 duration-200'>
					<h2 className='text-xl font-bold mb-6'>Wyślij do</h2>

					<div className='mb-6'>
						<label className='text-xs font-bold text-slate-500 uppercase tracking-wider mb-2 block'>
							Adres odbiorcy
						</label>
						<div className='flex gap-2'>
							<input
								type='text'
								placeholder='Wklej adres (np. 0x...)'
								value={addressInput}
								readOnly
								className='flex-1 border-2 border-slate-200 rounded-xl p-3 focus:border-blue-500 focus:outline-none font-mono text-sm bg-slate-50'
							/>
							{/* Moduł 2: przycisk wklejania ze schowka */}
							{scenarioOrder === 2 && (
								<button
									onClick={handlePasteFromClipboard}
									title='Wklej ze schowka'
									className='flex items-center gap-1 bg-blue-100 hover:bg-blue-200 text-blue-700 font-bold px-3 rounded-xl transition-colors border-2 border-blue-200'>
									<Clipboard size={18} />
									<span className='text-xs'>Wklej</span>
								</button>
							)}
						</div>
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
							Dostępne: {ethBalance} ETH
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

			{/* SUCCESS SCREEN */}
			{view === 'success-transfer' && (
				<TransactionSuccess 
					title="Wysłano ETH"
					amount={lastTxAmount}
					symbol="ETH"
					onClose={() => setView('home')}
				/>
			)}
		</div>
	);
}
