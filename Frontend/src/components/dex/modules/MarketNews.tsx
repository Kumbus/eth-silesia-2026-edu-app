'use client';

import { Loader2, Newspaper } from 'lucide-react';
import { MarketEvent } from '../types';

interface MarketNewsProps {
	events: MarketEvent[];
	loading: boolean;
	hasMore: boolean;
	lastEventRef: (node: HTMLDivElement | null) => void;
}

export default function MarketNews({ events, loading, hasMore, lastEventRef }: MarketNewsProps) {
	return (
		<aside className='w-72 shrink-0 border-r border-white/10 flex flex-col bg-[#111318] overflow-hidden'>
			<div className='px-4 py-3 border-b border-white/10 flex items-center gap-2'>
				<Loader2 size={15} className={`text-violet-400 ${loading ? 'animate-spin' : 'hidden'}`} />
				<Newspaper size={15} className={`text-slate-400 ${loading ? 'hidden' : ''}`} />
				<span className='text-xs font-bold uppercase tracking-wider text-slate-400'>Dynamic Market Events</span>
			</div>
			<div className='flex-1 overflow-y-auto custom-scrollbar divide-y divide-white/5'>
				{events.map((e, idx) => {
					const isUrgent = e.severity >= 2;
					const timeAgo = Math.floor((Date.now() - new Date(e.created_at).getTime()) / 60000);
					
					return (
						<div 
							key={e.id} 
							ref={idx === events.length - 1 ? lastEventRef : null}
							className={`px-4 py-3 hover:bg-white/5 cursor-pointer transition-all border-l-4 ${
								isUrgent ? 'border-red-500 bg-red-500/5' : 'border-transparent'
							}`}
						>
							<div className='flex items-center justify-between mb-1'>
								<span className={`text-[9px] font-black uppercase tracking-widest px-1.5 py-0.5 rounded ${
									isUrgent ? 'bg-red-500 text-white' : 'bg-slate-800 text-slate-400'
								}`}>
									{e.event_type}
								</span>
								<span className='text-[10px] text-slate-600 font-bold'>{timeAgo === 0 ? 'Now' : `${timeAgo}m ago`}</span>
							</div>
							<p className='text-sm font-bold text-white mb-1 leading-tight'>{e.title}</p>
							<p className='text-xs text-slate-400 leading-relaxed mb-1'>{e.content}</p>
							{isUrgent && (
								<div className='flex items-center gap-1.5 text-[10px] text-red-400 font-black uppercase mt-2'>
									<div className='w-1.5 h-1.5 rounded-full bg-red-400 animate-pulse' />
									Market Alert
								</div>
							)}
						</div>
					);
				})}
				{loading && (
					<div className='p-4 flex justify-center'><Loader2 className='animate-spin text-slate-700' size={20} /></div>
				)}
				{!hasMore && events.length > 0 && (
					<div className='p-4 text-center text-[10px] text-slate-600 font-bold uppercase tracking-widest'>End of history</div>
				)}
			</div>
		</aside>
	);
}
