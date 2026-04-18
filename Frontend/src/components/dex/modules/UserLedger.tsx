'use client';

import { ArrowUpDown, Loader2 } from 'lucide-react';
import { UserExchange } from '../types';

interface UserLedgerProps {
	trades: UserExchange[];
	loading: boolean;
	hasMore: boolean;
	lastHistoryRef: (node: HTMLDivElement | null) => void;
}

export default function UserLedger({ trades, loading, hasMore, lastHistoryRef }: UserLedgerProps) {
	return (
		<div className='flex-1 flex flex-col overflow-hidden animate-in fade-in slide-in-from-bottom-2 duration-400'>
			<div className='grid grid-cols-[1.5fr_1.5fr_1fr_1fr] px-6 py-4 text-[10px] text-slate-500 font-bold uppercase tracking-widest border-b border-white/10 bg-[#0d0f14]/50'>
				<span>Z (From)</span>
				<span>Na (To)</span>
				<span className='text-right'>Nagroda</span>
				<span className='text-right'>Data & Czas</span>
			</div>
			<div className='flex-1 overflow-y-auto custom-scrollbar divide-y divide-white/5 bg-[#111318]/10'>
				{trades.map((t, idx) => (
					<div 
						key={t.id} 
						ref={idx === trades.length - 1 ? lastHistoryRef : null}
						className='grid grid-cols-[1.5fr_1.5fr_1fr_1fr] px-6 py-5 items-center hover:bg-white/5 transition-all group border-l-2 border-transparent hover:border-violet-500'
					>
						<div className='flex items-center gap-3'>
							<div className='flex flex-col'>
								<span className='text-base font-bold text-white'>{parseFloat(t.from_amount).toLocaleString(undefined, { maximumFractionDigits: 4 })}</span>
								<span className='text-[10px] text-slate-500 font-bold'>{t.from_coin.symbol}</span>
							</div>
						</div>
						<div className='flex items-center gap-3'>
							<div className='flex flex-col'>
								<span className='text-base font-bold text-emerald-400'>+{parseFloat(t.to_amount).toLocaleString(undefined, { maximumFractionDigits: 4 })}</span>
								<span className='text-[10px] text-slate-500 font-bold'>{t.to_coin.symbol}</span>
							</div>
						</div>
						<div className='text-right'>
							<span className='text-xs bg-violet-500/10 text-violet-400 border border-violet-500/20 font-black px-1.5 py-1 rounded-lg'>
								+{t.xp_gained} XP
							</span>
						</div>
						<div className='text-right flex flex-col'>
							<span className='text-sm text-slate-400 font-mono'>
								{new Date(t.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
							</span>
							<span className='text-[10px] text-slate-600 font-bold uppercase'>
								{new Date(t.created_at).toLocaleDateString([], { day: '2-digit', month: 'short' })}
							</span>
						</div>
					</div>
				))}
				{loading && (
					<div className='p-12 flex justify-center'><Loader2 className='animate-spin text-violet-500' size={32} /></div>
				)}
				{!hasMore && trades.length > 0 && (
					<div className='p-10 text-center text-[10px] text-slate-600 font-bold uppercase tracking-[0.2em] opacity-50'>
						--- End of Transaction Records ---
					</div>
				)}
				{trades.length === 0 && !loading && (
					<div className='flex-1 flex flex-col items-center justify-center p-20 text-slate-600'>
						<ArrowUpDown size={48} className='mb-4 opacity-10' />
						<p className='text-lg font-bold text-white/20'>Brak historii transakcji</p>
						<p className='text-sm text-slate-500 mt-1 uppercase tracking-wider font-bold'>Zacznij handlować, aby zapełnić swój ledger</p>
					</div>
				)}
			</div>
		</div>
	);
}
