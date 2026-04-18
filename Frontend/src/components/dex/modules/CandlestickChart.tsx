'use client';

import { Candle } from '../types';

interface CandlestickChartProps {
	candles: Candle[];
}

export default function CandlestickChart({ candles }: CandlestickChartProps) {
	const W = 600, H = 200;
	const PAD = { top: 20, bottom: 20, left: 10, right: 10 };
	
	if (candles.length === 0) {
		return (
			<div className='w-full h-full flex items-center justify-center text-slate-600 text-sm'>
				Brak danych rynkowych
			</div>
		);
	}
	
	const minVal = Math.min(...candles.map(c => c.l));
	const maxVal = Math.max(...candles.map(c => c.h));
	const priceRange = maxVal - minVal || maxVal * 0.01;
	
	// Add 10% vertical padding
	const min = minVal - priceRange * 0.1;
	const max = maxVal + priceRange * 0.1;
	const range = max - min;
	
	const rawCw = (W - PAD.left - PAD.right) / Math.max(candles.length, 40);
	const cw = Math.min(rawCw, 24); // Cap candle width
	const totalWidth = cw * candles.length;
	const startX = PAD.left + (W - PAD.left - PAD.right - totalWidth) / 2;

	const scaleY = (v: number) => PAD.top + (1 - (v - min) / range) * (H - PAD.top - PAD.bottom);

	return (
		<svg viewBox={`0 0 ${W} ${H}`} className='w-full h-full' preserveAspectRatio='none'>
			{candles.map((c, i) => {
				const x = startX + i * cw + cw / 2;
				const bodyTop = scaleY(Math.max(c.o, c.c));
				const bodyBot = scaleY(Math.min(c.o, c.c));
				const bull = c.c >= c.o;
				const color = bull ? '#22c55e' : '#ef4444';
				const bodyH = Math.max(bodyBot - bodyTop, 1);
				return (
					<g key={i}>
						<line x1={x} x2={x} y1={scaleY(c.h)} y2={scaleY(c.l)} stroke={color} strokeWidth={1.5} opacity={0.6} />
						<rect x={x - cw * 0.35} y={bodyTop} width={cw * 0.7} height={bodyH} fill={color} rx={1} />
					</g>
				);
			})}
		</svg>
	);
}
