'use client';

import { CheckCircle2, ArrowRight, ExternalLink } from 'lucide-react';

interface TransactionSuccessProps {
	title: string;
	amount: string;
	symbol: string;
	onClose: () => void;
	compact?: boolean;
	dark?: boolean;
}

export default function TransactionSuccess({ 
	title, 
	amount, 
	symbol, 
	onClose, 
	compact, 
	dark = false 
}: TransactionSuccessProps) {
	const bgColor = dark ? 'bg-[#0d0f14]' : 'bg-white';
	const textColor = dark ? 'text-white' : 'text-slate-800';
	const subTextColor = dark ? 'text-slate-400' : 'text-slate-500';
	const cardColor = dark ? 'bg-white/5 border-white/10' : 'bg-slate-50 border-slate-100';

	return (
		<div className={`flex flex-col items-center justify-center p-6 text-center`}>
			<div className="relative mb-8">
				<div className="absolute inset-0 bg-emerald-500 rounded-full blur-2xl opacity-20 animate-pulse" />
				<div className={`relative w-20 h-20 rounded-full flex items-center justify-center border-4 ${dark ? 'border-emerald-500/30' : 'border-emerald-100'}`}>
					<CheckCircle2 color="#10b981" size={48} strokeWidth={3} />
				</div>
			</div>
			
			<div className="space-y-2 mb-8">
				<h2 className={`font-extrabold tracking-tight ${compact ? 'text-lg' : 'text-2xl'} ${textColor}`}>
					{title}
				</h2>
				<p className={`text-xs font-medium ${subTextColor}`}>
					Transakcja została przetworzona i potwierdzona w sieci.
				</p>
			</div>
			
			<div className={`rounded-3xl p-6 border-2 mb-8 ${cardColor} transition-transform hover:scale-[1.02]`}>
				<p className={`text-[10px] font-bold uppercase tracking-[0.2em] mb-2 ${dark ? 'text-slate-500' : 'text-slate-400'}`}>
					Wartość transakcji
				</p>
				<p className={`font-mono font-bold leading-none ${compact ? 'text-2xl' : 'text-4xl'} ${textColor}`}>
					{amount} <span className="text-emerald-500">{symbol}</span>
				</p>
				
				<div className={`mt-4 pt-4 border-t flex items-center justify-between ${dark ? 'border-white/5' : 'border-slate-200/50'}`}>
					<span className="text-[10px] font-bold text-slate-500">Status</span>
					<div className="flex items-center gap-1.5">
						<div className="w-1.5 h-1.5 bg-emerald-500 rounded-full animate-ping" />
						<span className="text-[10px] font-bold text-emerald-500 uppercase">Confirmed</span>
					</div>
				</div>
			</div>
			
			<div className="space-y-4">
				<button 
					onClick={onClose}
					className={`w-full font-bold py-4 rounded-2xl transition-all flex items-center justify-center gap-2 active:scale-95 ${
						dark 
							? 'bg-blue-600 hover:bg-blue-500 text-white shadow-lg shadow-blue-500/20' 
							: 'bg-slate-900 hover:bg-slate-800 text-white shadow-xl shadow-slate-900/10'
					}`}
				>
					Wróć do portfela
				</button>
			</div>
		</div>
	);
}
