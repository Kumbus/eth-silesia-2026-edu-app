'use client';

import { useState, useMemo, useEffect, useCallback, useRef } from 'react';
import { ArrowUpDown, X, TrendingUp, TrendingDown, Loader2 } from 'lucide-react';
import Cookies from 'js-cookie';

import { useCoinList, type Coin } from '@/hooks/useCoinList';
import { useBalances } from '@/hooks/useBalances';
import { usePools } from '@/hooks/usePools';
import { fetchApi } from '@/lib/api';

import { 
	TradeRecord, 
	UserExchange, 
	MarketEvent, 
	REAL_MIN_IN_MS, 
	buildCandles 
} from './types';

// Modules
import CandlestickChart from './modules/CandlestickChart';
import SwapPanel from './modules/SwapPanel';
import MarketNews from './modules/MarketNews';
import UserLedger from './modules/UserLedger';

interface FullscreenDEXProps {
	onClose: () => void;
	onSwapSuccess?: () => void;
}

export default function FullscreenDEX({ onClose, onSwapSuccess }: FullscreenDEXProps) {
	const { coins, loading: coinsLoading, refresh: refreshCoins } = useCoinList();
	const { balances, refreshBalances } = useBalances();
	const { pools, loading: poolsLoading } = usePools();
	
	const [selectedCoin, setSelectedCoin] = useState<Coin | null>(null);
	const [trades, setTrades] = useState<TradeRecord[]>([]);
	const [activeTab, setActiveTab] = useState<'chart' | 'history'>('chart');

	// --- MARKET EVENTS LOGIC ---
	const [events, setEvents] = useState<MarketEvent[]>([]);
	const [eventPage, setEventPage] = useState(1);
	const [hasMoreEvents, setHasMoreEvents] = useState(true);
	const [loadingEvents, setLoadingEvents] = useState(false);
	const eventsLoadingRef = useRef(false);

	const fetchEvents = useCallback(async (page: number, append = true) => {
		if (eventsLoadingRef.current) return;
		eventsLoadingRef.current = true;
		setLoadingEvents(true);
		try {
			const res = await fetchApi(`/api/events?page=${page}&page_size=10`) as Response;
			if (res.ok) {
				const data = await res.json();
				if (Array.isArray(data)) {
					if (append) {
						setEvents(prev => {
							const existingIds = new Set(prev.map(e => e.id));
							const uniqueNew = data.filter(e => !existingIds.has(e.id));
							return [...prev, ...uniqueNew].sort((a,b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime());
						});
					} else {
						setEvents(prev => {
							const existingIds = new Set(prev.map(e => e.id));
							const uniqueNew = data.filter(e => !existingIds.has(e.id));
							return [...uniqueNew, ...prev].sort((a,b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime());
						});
					}
					setHasMoreEvents(data.length === 10);
				}
			}
		} catch (e) {
			console.error('Błąd pobierania eventów:', e);
		} finally {
			setLoadingEvents(false);
			eventsLoadingRef.current = false;
		}
	}, []);

	useEffect(() => {
		fetchEvents(1);
		const pollInterval = setInterval(() => fetchEvents(1, false), 10000);
		return () => clearInterval(pollInterval);
	}, [fetchEvents]);

	useEffect(() => {
		if (eventPage > 1) fetchEvents(eventPage, true);
	}, [eventPage, fetchEvents]);

	const eventObserver = useRef<IntersectionObserver | null>(null);
	const lastEventRef = useCallback((node: HTMLDivElement | null) => {
		if (loadingEvents || !hasMoreEvents) return;
		if (eventObserver.current) eventObserver.current.disconnect();
		eventObserver.current = new IntersectionObserver(entries => {
			if (entries[0].isIntersecting) setEventPage(prev => prev + 1);
		});
		if (node) eventObserver.current.observe(node);
	}, [loadingEvents, hasMoreEvents]);

	// --- GLOBAL TRADES FETCHING (For Chart) ---
	const fetchTrades = useCallback(async () => {
		try {
			const token = Cookies.get('access_token');
			const res = await fetch('http://localhost:8000/api/exchange/history/all', {
				headers: token ? { Authorization: `Bearer ${token}` } : undefined,
			});
			if (res.ok) {
				const data = await res.json();
				if (Array.isArray(data)) setTrades(data);
			}
		} catch (e) { console.error('Błąd pobierania historii transakcji:', e); }
	}, []);

	useEffect(() => {
		fetchTrades();
		const interval = setInterval(fetchTrades, 5000);
		return () => clearInterval(interval);
	}, [fetchTrades]);

	// --- USER HISTORY LOGIC ---
	const [historyTrades, setHistoryTrades] = useState<UserExchange[]>([]);
	const [historyPage, setHistoryPage] = useState(1);
	const [hasMoreHistory, setHasMoreHistory] = useState(true);
	const [loadingHistory, setLoadingHistory] = useState(false);
	const loadingRef = useRef(false);

	const fetchHistory = useCallback(async (page: number, append = true) => {
		if (loadingRef.current) return;
		loadingRef.current = true;
		setLoadingHistory(true);
		try {
			const token = Cookies.get('access_token');
			const res = await fetch(`http://localhost:8000/api/exchange/history?page=${page}&page_size=10`, {
				headers: token ? { Authorization: `Bearer ${token}` } : undefined,
			});
			if (res.ok) {
				const data = await res.json();
				if (Array.isArray(data)) {
					if (append) {
						setHistoryTrades(prev => {
							const ids = new Set(prev.map(t => t.id));
							const unique = data.filter(t => !ids.has(t.id));
							return [...prev, ...unique];
						});
					} else { setHistoryTrades(data); }
					setHasMoreHistory(data.length === 10);
				}
			}
		} catch (e) { console.error('Błąd history:', e); }
		finally {
			setLoadingHistory(false);
			loadingRef.current = false;
		}
	}, []);

	useEffect(() => {
		if (activeTab === 'history' && historyTrades.length === 0) fetchHistory(1);
	}, [activeTab, fetchHistory, historyTrades.length]);

	useEffect(() => {
		if (activeTab === 'history' && historyPage > 1) fetchHistory(historyPage, true);
	}, [historyPage, activeTab, fetchHistory]);

	const historyObserver = useRef<IntersectionObserver | null>(null);
	const lastHistoryRef = useCallback((node: HTMLDivElement | null) => {
		if (loadingHistory || !hasMoreHistory) return;
		if (historyObserver.current) historyObserver.current.disconnect();
		historyObserver.current = new IntersectionObserver(entries => {
			if (entries[0].isIntersecting) setHistoryPage(prev => prev + 1);
		});
		if (node) historyObserver.current.observe(node);
	}, [loadingHistory, hasMoreHistory]);

	const handleSwapSuccess = () => {
		refreshCoins();
		fetchTrades();
		refreshBalances();
		fetchHistory(1, false);
		onSwapSuccess?.();
	};

	// Metrics and Candles
	const coinMetrics = useMemo(() => {
		const now = Date.now();
		const windowStart = now - REAL_MIN_IN_MS;
		return coins.map(coin => {
			const relevant = trades.filter(t => t.from_coin.id === coin.id || t.to_coin.id === coin.id);
			const recent = relevant.filter(t => new Date(t.created_at).getTime() > windowStart);
			const older = relevant.filter(t => new Date(t.created_at).getTime() <= windowStart).sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime());
			let change = 0;
			if (recent.length > 0) {
				const currentPrice = Number(coin.price);
				const baselineTrade = older[0] || recent[recent.length - 1];
				const baselinePrice = baselineTrade.from_coin.id === coin.id 
					? Number(baselineTrade.to_amount) / Number(baselineTrade.from_amount)
					: Number(baselineTrade.from_amount) / Number(baselineTrade.to_amount);
				if (baselinePrice > 0) change = ((currentPrice - baselinePrice) / baselinePrice) * 100;
			}
			return { ...coin, simulatedChange: change };
		}).sort((a, b) => Number(b.price) - Number(a.price));
	}, [coins, trades]);

	const candles = useMemo(() => {
		if (!selectedCoin) return [];
		return buildCandles(trades, selectedCoin.symbol, coins);
	}, [trades, selectedCoin, coins]);

	useEffect(() => {
		if (coins.length > 0 && !selectedCoin) setSelectedCoin(coins[0]);
	}, [coins, selectedCoin]);


	return (
		<div className='fixed inset-0 z-[200] bg-[#0d0f14] text-white flex flex-col overflow-hidden'>
			{/* Top Bar */}
			<div className='flex items-center justify-between px-6 py-3 border-b border-white/10 bg-[#111318] shrink-0'>
				<div className='flex items-center gap-3'>
					<div className='w-8 h-8 rounded-xl bg-gradient-to-br from-violet-600 to-pink-500 flex items-center justify-center'>
						<ArrowUpDown size={16} />
					</div>
					<span className='font-extrabold text-lg tracking-tight'>EthDEX</span>
					<span className='text-xs bg-violet-500/20 text-violet-400 border border-violet-500/30 px-2 py-0.5 rounded-full font-bold'>PRO</span>
				</div>
				<div className='flex items-center gap-4 text-xs text-slate-400'>
					<span>Ethereum Mainnet</span>
					<div className='w-2 h-2 rounded-full bg-green-400 animate-pulse' />
					<button onClick={onClose} className='text-slate-400 hover:text-white transition-colors ml-2'>
						<X size={20} />
					</button>
				</div>
			</div>

			{/* Content Body */}
			<div className='flex-1 flex overflow-hidden'>
				<MarketNews 
					events={events} 
					loading={loadingEvents} 
					hasMore={hasMoreEvents} 
					lastEventRef={lastEventRef} 
				/>

				{/* Center: Market Dashboard */}
				<div className='flex-1 flex flex-col overflow-hidden'>
					<div className='px-6 py-4 flex items-center justify-between border-b border-white/10 bg-[#111318]/50 shrink-0'>
						<div className='flex items-center gap-6'>
							<button onClick={() => setActiveTab('chart')} className={`text-sm font-bold flex items-center gap-2 ${activeTab === 'chart' ? 'text-white' : 'text-slate-500 hover:text-slate-300'}`}>
								<TrendingUp size={16} className={activeTab === 'chart' ? 'text-violet-400' : ''} /> Rynek & Wykresy
							</button>
							<button onClick={() => setActiveTab('history')} className={`text-sm font-bold flex items-center gap-2 ${activeTab === 'history' ? 'text-white' : 'text-slate-500 hover:text-slate-300'}`}>
								<ArrowUpDown size={16} className={activeTab === 'history' ? 'text-violet-400' : ''} /> Twoja Historia
							</button>
						</div>
						{activeTab === 'chart' && selectedCoin && (
							<div className='flex items-center gap-3 animate-in fade-in slide-in-from-right-2 duration-300'>
								<div className='w-6 h-6 rounded-full flex items-center justify-center font-bold text-[10px]' style={{ backgroundColor: selectedCoin.color + '33', color: selectedCoin.color }}>
									{selectedCoin.symbol.slice(0, 2)}
								</div>
								<span className='text-xs font-mono font-bold text-emerald-400'>
									${Number(selectedCoin.price).toLocaleString(undefined, { maximumFractionDigits: 6 })}
								</span>
							</div>
						)}
					</div>

					{activeTab === 'chart' ? (
						<>
							<div className='grid grid-cols-[2fr_1fr_1fr_1fr] px-4 py-2 border-b border-white/10 text-xs font-bold text-slate-500 uppercase tracking-wider bg-[#0d0f14]/50'>
								<span>#  Token</span><span className='text-right'>Cena</span><span className='text-right'>24h %</span><span className='text-right'>MCap</span>
							</div>
							<div className='overflow-y-auto max-h-64 divide-y divide-white/5 shrink-0 bg-[#111318]/20'>
								{coinsLoading ? <div className='p-8 flex justify-center'><Loader2 className='animate-spin text-slate-500' /></div> : coinMetrics.map((coin, idx) => (
									<div key={coin.id} onClick={() => setSelectedCoin(coin)} className={`grid grid-cols-[2fr_1fr_1fr_1fr] px-4 py-3 cursor-pointer transition-colors text-sm ${selectedCoin?.id === coin.id ? 'bg-violet-500/10 border-l-2 border-violet-500' : 'hover:bg-white/5'}`}>
										<div className='flex items-center gap-2'>
											<span className='text-slate-600 w-5 text-xs'>{idx + 1}</span>
											<div className='w-7 h-7 rounded-full flex items-center justify-center font-bold text-[10px]' style={{ backgroundColor: coin.color + '33', color: coin.color }}>{coin.symbol.slice(0, 2)}</div>
											<div><p className='font-bold text-white'>{coin.symbol}</p><p className='text-xs text-slate-500'>{coin.name}</p></div>
										</div>
										<span className='text-right font-mono font-bold self-center'>${Number(coin.price) > 0 ? Number(coin.price).toLocaleString(undefined, { maximumFractionDigits: 6 }) : '—'}</span>
										<span className={`text-right font-bold self-center flex items-center justify-end gap-1 ${coin.simulatedChange >= 0 ? 'text-emerald-400' : 'text-red-400'}`}>
											{coin.simulatedChange >= 0 ? <TrendingUp size={12} /> : <TrendingDown size={12} />} {coin.simulatedChange >= 0 ? '+' : ''}{coin.simulatedChange.toFixed(2)}%
										</span>
										<span className='text-right text-slate-400 self-center'>{coin.mcap}</span>
									</div>
								))}
							</div>
							<div className='flex-1 p-4 flex flex-col overflow-hidden'>
								{selectedCoin ? (
									<div className='flex-1 bg-black/20 rounded-2xl p-4 overflow-hidden border border-white/5 relative group shadow-inner'>
										<CandlestickChart candles={candles} />
										<div className='absolute bottom-4 left-4 flex items-center gap-2 text-[10px] text-slate-500 font-bold uppercase tracking-widest bg-black/40 px-3 py-1.5 rounded-full border border-white/5 backdrop-blur-md'>
											<TrendingUp size={10} className='text-violet-400' /> {selectedCoin.symbol} / USDC • 1m Intervals
										</div>
									</div>
								) : <div className='flex-1 flex items-center justify-center'><Loader2 className='animate-spin text-slate-600' /></div>}
							</div>
						</>
					) : (
						<UserLedger 
							trades={historyTrades} 
							loading={loadingHistory} 
							hasMore={hasMoreHistory} 
							lastHistoryRef={lastHistoryRef} 
						/>
					)}
				</div>

				{/* Right: Swap Panel */}
				<aside className='w-80 shrink-0 border-l border-white/10 bg-[#111318] p-5 overflow-y-auto'>
					<SwapPanel coins={coins} balances={balances} pools={pools} onSwapSuccess={handleSwapSuccess} />
				</aside>
			</div>
		</div>
	);
}
