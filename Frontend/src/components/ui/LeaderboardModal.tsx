'use client';

import React, { useState, useEffect, useRef, useCallback } from 'react';
import { Trophy, X, Star, Coins, User, Loader2 } from 'lucide-react';
import { fetchApi } from '@/lib/api';

interface XPRankItem {
	rank: number;
	user_id: string;
	full_name: string | null;
	avatar_url: string | null;
	xp: number;
	level: number;
}

interface TradingRankItem {
	rank: number;
	user_id: string;
	full_name: string | null;
	avatar_url: string | null;
	portfolio_value_usdc: number;
}

type LeaderboardTab = 'xp' | 'trading';

export default function LeaderboardModal({ isOpen, onClose }: { isOpen: boolean; onClose: () => void }) {
	const [activeTab, setActiveTab] = useState<LeaderboardTab>('xp');
	const [items, setItems] = useState<any[]>([]);
	const [page, setPage] = useState(1);
	const [loading, setLoading] = useState(false);
	const [hasMore, setHasMore] = useState(true);
	const PAGE_SIZE = 15;

	const observer = useRef<IntersectionObserver | null>(null);
	const lastElementRef = useCallback((node: HTMLDivElement | null) => {
		if (loading) return;
		if (observer.current) observer.current.disconnect();
		observer.current = new IntersectionObserver(entries => {
			if (entries[0].isIntersecting && hasMore) {
				setPage(prev => prev + 1);
			}
		});
		if (node) observer.current.observe(node);
	}, [loading, hasMore]);

	const fetchLeaderboard = useCallback(async (reset = false) => {
		if (loading) return;
		setLoading(true);
		try {
			const currentPage = reset ? 1 : page;
			const endpoint = activeTab === 'xp' ? '/api/leaderboard/xp' : '/api/leaderboard/trading';
			const res = await fetchApi(endpoint, {
				params: {
					page: currentPage.toString(),
					page_size: PAGE_SIZE.toString(),
				}
			}) as Response;

			if (res.ok) {
				const data = await res.json();
				if (reset) {
					setItems(data);
				} else {
					setItems(prev => [...prev, ...data]);
				}
				setHasMore(data.length === PAGE_SIZE);
			}
		} catch (error) {
			console.error('Failed to fetch leaderboard:', error);
		} finally {
			setLoading(false);
		}
	}, [activeTab, page, loading]);

	// Reset and fetch when tab changes
	useEffect(() => {
		if (!isOpen) return;
		setItems([]);
		setPage(1);
		setHasMore(true);
		fetchLeaderboard(true);
	}, [activeTab, isOpen]);

	// Fetch when page changes (infinite scroll)
	useEffect(() => {
		if (page > 1) {
			fetchLeaderboard();
		}
	}, [page]);

	if (!isOpen) return null;

	return (
		<div className='fixed inset-0 z-[100] flex items-center justify-center p-4'>
			{/* Backdrop */}
			<div className='absolute inset-0 bg-slate-950/60 backdrop-blur-sm' onClick={onClose} />

			{/* Modal Container */}
			<div className='relative w-full max-w-2xl bg-slate-900/90 border border-white/10 rounded-[32px] shadow-2xl overflow-hidden flex flex-col max-h-[85vh]'>
				
				{/* Header */}
				<div className='p-6 border-b border-white/5 flex items-center justify-between bg-gradient-to-r from-violet-600/20 to-pink-500/20'>
					<div className='flex items-center gap-3'>
						<div className='w-10 h-10 bg-amber-500 rounded-xl flex items-center justify-center text-white shadow-lg shadow-amber-900/40'>
							<Trophy size={22} fill='currentColor' />
						</div>
						<div>
							<h2 className='text-xl font-black text-white tracking-tight uppercase'>Leaderboard</h2>
							<p className='text-xs text-slate-400 font-bold'>Ranking najlepszych graczy</p>
						</div>
					</div>
					<button onClick={onClose} className='p-2 hover:bg-white/10 rounded-full transition-colors text-slate-400'>
						<X size={24} />
					</button>
				</div>

				{/* Tabs */}
				<div className='p-4 flex gap-2 bg-slate-950/30'>
					<button
						onClick={() => setActiveTab('xp')}
						className={`flex-1 py-3 px-4 rounded-xl font-bold text-sm transition-all flex items-center justify-center gap-2 ${
							activeTab === 'xp' ? 'bg-violet-600 text-white shadow-lg shadow-violet-900/40' : 'text-slate-500 hover:bg-white/5'
						}`}>
						<Star size={16} fill={activeTab === 'xp' ? 'currentColor' : 'none'} />
						Ranking XP
					</button>
					<button
						onClick={() => setActiveTab('trading')}
						className={`flex-1 py-3 px-4 rounded-xl font-bold text-sm transition-all flex items-center justify-center gap-2 ${
							activeTab === 'trading' ? 'bg-pink-600 text-white shadow-lg shadow-pink-900/40' : 'text-slate-500 hover:bg-white/5'
						}`}>
						<Coins size={16} />
						Ranking Trading
					</button>
				</div>

				{/* List Container */}
				<div className='flex-1 overflow-y-auto px-6 py-4 space-y-3 custom-scrollbar'>
					{items.map((item, index) => {
						const isTop3 = item.rank <= 3;
						const rankColors = ['from-amber-300 to-amber-500', 'from-slate-300 to-slate-400', 'from-orange-400 to-orange-600'];
						
						return (
							<div 
								key={`${item.user_id}-${index}`}
								ref={index === items.length - 1 ? lastElementRef : null}
								className={`group flex items-center justify-between p-4 rounded-2xl border transition-all hover:scale-[1.01] ${
									isTop3 ? 'bg-white/5 border-white/10' : 'bg-transparent border-white/5'
								}`}
							>
								<div className='flex items-center gap-4'>
									<div className={`w-10 h-10 rounded-xl flex items-center justify-center font-black text-lg ${
										isTop3 ? `bg-gradient-to-br ${rankColors[item.rank-1]} text-slate-900 shadow-lg shadow-white/5` : 'text-slate-500'
									}`}>
										{item.rank}
									</div>
									
									<div className='flex items-center gap-3'>
										<div className='w-12 h-12 rounded-full overflow-hidden border-2 border-white/10 bg-slate-800 flex items-center justify-center'>
											{item.avatar_url ? (
												<img src={item.avatar_url} alt='' className='w-full h-full object-cover' />
											) : (
												<User size={24} className='text-slate-600' />
											)}
										</div>
										<div>
											<p className='font-bold text-white text-base'>{item.full_name || 'Gracz'}</p>
											{activeTab === 'xp' && (
												<p className='text-xs font-bold text-slate-500'>Poziom {item.level}</p>
											)}
										</div>
									</div>
								</div>

								<div className='text-right'>
									{activeTab === 'xp' ? (
										<div className='flex flex-col items-end'>
											<span className='text-lg font-black text-amber-500 flex items-center gap-1.5'>
												<Star size={16} fill='currentColor' /> {item.xp?.toLocaleString() || '0'}
											</span>
											<span className='text-[10px] font-bold text-slate-500 uppercase tracking-widest'>Total XP</span>
										</div>
									) : (
										<div className='flex flex-col items-end'>
											<span className='text-lg font-black text-emerald-400 flex items-center gap-1.5'>
												${Number(item.portfolio_value_usdc || 0).toLocaleString(undefined, { maximumFractionDigits: 2 })}
											</span>
											<span className='text-[10px] font-bold text-slate-500 uppercase tracking-widest'>Net Worth</span>
										</div>
									)}
								</div>
							</div>
						);
					})}

					{loading && (
						<div className='py-8 flex items-center justify-center gap-3 text-slate-500'>
							<Loader2 className='animate-spin' size={24} />
							<span className='font-bold text-sm tracking-wide uppercase'>Ładowanie...</span>
						</div>
					)}

					{!hasMore && items.length > 0 && (
						<div className='py-8 text-center'>
							<p className='text-xs font-bold text-slate-600 uppercase tracking-[0.2em]'>— To już koniec zestawienia —</p>
						</div>
					)}
					
					{!loading && items.length === 0 && (
						<div className='flex-1 flex flex-col items-center justify-center py-20 opacity-30'>
							<Trophy size={64} className='mb-4' />
							<p className='font-bold text-lg'>Brak danych</p>
						</div>
					)}
				</div>
			</div>
		</div>
	);
}
