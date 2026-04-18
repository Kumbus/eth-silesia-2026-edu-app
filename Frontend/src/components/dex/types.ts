import { type Coin } from '@/hooks/useCoinList';

export interface TradeRecord {
	id: string;
	from_coin: { id: string; symbol: string; name: string };
	to_coin: { id: string; symbol: string; name: string };
	from_amount: string;
	to_amount: string;
	created_at: string;
}

export interface UserExchange {
	id: string;
	actor_id: string;
	from_coin: { id: string; symbol: string; name: string };
	to_coin: { id: string; symbol: string; name: string };
	from_amount: string;
	to_amount: string;
	xp_gained: number;
	created_at: string;
}

export interface Candle { 
	time: number; 
	o: number; 
	h: number; 
	l: number; 
	c: number; 
}

export interface MarketEvent {
	id: string;
	title: string;
	content: string;
	event_type: string;
	severity: number;
	status: string;
	is_follow_up: boolean;
	anchor_event_id?: string;
	follow_up_streak: number;
	created_at: string;
}

export const REAL_MIN_IN_MS = 60 * 1000;
export const STABLES = ['USDC', 'USDT', 'DAI'];

export function buildCandles(trades: TradeRecord[], coinSymbol: string, coins: Coin[]): Candle[] {
	if (coinSymbol === 'USDC') {
		const now = Date.now();
		return [{ time: now, o: 1, h: 1, l: 1, c: 1 }];
	}

	const points: { time: number; price: number }[] = trades
		.map(t => {
			const fromAm = Math.abs(parseFloat(t.from_amount));
			const toAm = Math.abs(parseFloat(t.to_amount));
			if (fromAm === 0 || toAm === 0) return null;

			let priceInCounterToken: number | null = null;
			let counterTokenSymbol: string | null = null;

			if (t.from_coin.symbol === coinSymbol) {
				priceInCounterToken = toAm / fromAm;
				counterTokenSymbol = t.to_coin.symbol;
			} else if (t.to_coin.symbol === coinSymbol) {
				priceInCounterToken = fromAm / toAm;
				counterTokenSymbol = t.from_coin.symbol;
			}

			if (priceInCounterToken === null || !counterTokenSymbol) return null;

			let normalizedPrice = priceInCounterToken;
			if (counterTokenSymbol !== 'USDC') {
				const counterCoin = coins.find(c => c.symbol === counterTokenSymbol);
				if (counterCoin && counterCoin.price) {
					normalizedPrice = priceInCounterToken * Number(counterCoin.price);
				}
			}

			return { time: new Date(t.created_at).getTime(), price: normalizedPrice };
		})
		.filter((v): v is { time: number; price: number } => v !== null)
		.sort((a, b) => a.time - b.time);

	if (points.length === 0) return [];

	const bucketSize = 60 * 1000; 
	const buckets = new Map<number, number[]>();
	for (const p of points) {
		const bucket = Math.floor(p.time / bucketSize) * bucketSize;
		if (!buckets.has(bucket)) buckets.set(bucket, []);
		buckets.get(bucket)!.push(p.price);
	}

	const candles: Candle[] = Array.from(buckets.entries())
		.sort(([a], [b]) => a - b)
		.slice(-40)
		.map(([time, prices]) => ({
			time,
			o: prices[0],
			h: Math.max(...prices),
			l: Math.min(...prices),
			c: prices[prices.length - 1],
		}));

	return candles;
}
