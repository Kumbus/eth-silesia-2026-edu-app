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
	const bucketSize = 60 * 1000; // 1 minuta
	const now = Math.floor(Date.now() / bucketSize) * bucketSize;
	const startTime = now - 59 * bucketSize; // 60 minut wstecz (włącznie z aktualną)

	// Pobierz aktualną cenę monety jako punkt odniesienia (fallback)
	const coin = coins.find(c => c.symbol === coinSymbol);
	const initialPrice = coin && coin.price ? Number(coin.price) : 1;

	if (coinSymbol === 'USDC') {
		return Array.from({ length: 60 }).map((_, i) => ({
			time: startTime + i * bucketSize,
			o: 1, h: 1, l: 1, c: 1
		}));
	}

	// 1. Przetwórz wszystkie transakcje na punkty cenowe w USD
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
		.filter((v): v is { time: number; price: number } => v !== null && v.time >= startTime - bucketSize); // Bierzemy trochę więcej danych do inita

	// 2. Grupuj punkty w kubełki minutowe
	const buckets = new Map<number, number[]>();
	points.forEach(p => {
		const bucketTime = Math.floor(p.time / bucketSize) * bucketSize;
		if (!buckets.has(bucketTime)) buckets.set(bucketTime, []);
		buckets.get(bucketTime)!.push(p.price);
	});

	// 3. Generuj 60 świec, wypełniając luki poprzednią ceną
	const candles: Candle[] = [];
	let lastClose = initialPrice;

	// Znajdź pierwszą dostępną cenę przed oknem czasowym dla lepszego startu
	const preWindowPoints = points.filter(p => p.time < startTime).sort((a,b) => b.time - a.time);
	if (preWindowPoints.length > 0) {
		lastClose = preWindowPoints[0].price;
	}

	for (let i = 0; i < 60; i++) {
		const time = startTime + i * bucketSize;
		const prices = buckets.get(time);

		if (prices && prices.length > 0) {
			const open = prices[0];
			const close = prices[prices.length - 1];
			candles.push({
				time,
				o: open,
				h: Math.max(...prices),
				l: Math.min(...prices),
				c: close
			});
			lastClose = close;
		} else {
			// Brak transakcji w tej minucie - rysujemy "płaską" świecę o cenie z poprzedniej minuty
			candles.push({
				time,
				o: lastClose,
				h: lastClose,
				l: lastClose,
				c: lastClose
			});
		}
	}

	return candles;
}
