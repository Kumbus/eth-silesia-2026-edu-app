import { useEffect, useState, useCallback } from 'react';
import Cookies from 'js-cookie';

const SYMBOL_COLORS: Record<string, string> = {
	ETH: '#627EEA', BTC: '#F7931A', SOL: '#9945FF', USDC: '#2775CA',
	USDT: '#26A17B', DAI: '#F5AC37', BNB: '#F0B90B', AVAX: '#E84142',
	LINK: '#375BD2', UNI: '#FF007A', MATIC: '#8247E5', ARB: '#28A0F0',
	OP: '#FF0420', WBTC: '#F7931A', WETH: '#627EEA',
};

function symbolColor(symbol: string): string {
	if (SYMBOL_COLORS[symbol]) return SYMBOL_COLORS[symbol];
	let hash = 0;
	for (const c of symbol) hash = (hash * 31 + c.charCodeAt(0)) & 0xffffff;
	return `#${hash.toString(16).padStart(6, '0')}`;
}

export interface ApiCoin {
	id: string;
	name: string;
	symbol: string;
	icon_url: string;
	price: string;
}

interface TradeRecord {
	from_coin: { symbol: string };
	to_coin: { symbol: string };
	from_amount: string;
	to_amount: string;
	created_at: string;
}

export interface Coin {
	id: string;
	name: string;
	symbol: string;
	icon_url: string;
	price: number;
	color: string;
	change: number; // 24h % change (0 if no trade data)
	mcap: string;
}

/**
 * Derives the implied price of `symbol` from a single trade record.
 * If symbol is the from_coin, price = to_amount / from_amount.
 * If symbol is the to_coin, price = from_amount / to_amount.
 */
function tradePrice(trade: TradeRecord, symbol: string): number | null {
	const from = Math.abs(parseFloat(trade.from_amount));
	const to   = Math.abs(parseFloat(trade.to_amount));
	if (!from || !to || isNaN(from) || isNaN(to)) return null;
	if (trade.from_coin.symbol === symbol) return to / from;
	if (trade.to_coin.symbol  === symbol) return from / to;
	return null;
}

/**
 * Given a list of trades involving a coin, compute the 24h price change (%).
 * Strategy: compare the most recent trade price to the first trade price
 * from the 24h window. Falls back to 0 if insufficient data.
 */
function compute24hChange(trades: TradeRecord[], symbol: string): number {
	const now = Date.now();
	const cutoff = now - 24 * 3600 * 1000;

	// Build time-ordered price points
	const points = trades
		.filter(t => t.from_coin.symbol === symbol || t.to_coin.symbol === symbol)
		.map(t => ({ ts: new Date(t.created_at).getTime(), price: tradePrice(t, symbol) }))
		.filter(p => p.price !== null && !isNaN(p.ts)) as { ts: number; price: number }[];

	if (points.length < 2) return 0;
	points.sort((a, b) => a.ts - b.ts);

	const latest = points[points.length - 1].price;

	// Find the oldest point within the 24h window (or the earliest available)
	const inWindow = points.filter(p => p.ts >= cutoff);
	const reference = inWindow.length > 0 ? inWindow[0].price : points[0].price;

	if (!reference) return 0;
	const change = ((latest - reference) / reference) * 100;
	return parseFloat(change.toFixed(2));
}

export function useCoinList() {
	const [coins, setCoins] = useState<Coin[]>([]);
	const [loading, setLoading] = useState(true);

	const refresh = useCallback(async () => {
		try {
			const token = Cookies.get('access_token');
			const headers: RequestInit['headers'] = token
				? { Authorization: `Bearer ${token}` }
				: undefined;

			// Fetch coins and trade history in parallel
			const [coinsRes, historyRes] = await Promise.all([
				fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/coins`, { headers }),
				fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/exchange/history/all`, { headers }),
			]);

			let trades: TradeRecord[] = [];
			if (historyRes.ok) {
				const raw = await historyRes.json();
				if (Array.isArray(raw)) trades = raw;
			}

			if (coinsRes.ok) {
				const data: ApiCoin[] = await coinsRes.json();
				const mapped: Coin[] = data.map(c => ({
					id: c.id,
					name: c.name,
					symbol: c.symbol,
					icon_url: c.icon_url,
					price: parseFloat(c.price) || 0,
					color: symbolColor(c.symbol),
					change: compute24hChange(trades, c.symbol),
					mcap: '—',
				}));
				setCoins(mapped);
			}
		} catch (e) {
			console.error('Error fetching coin list:', e);
		} finally {
			setLoading(false);
		}
	}, []);

	useEffect(() => {
		refresh();
	}, [refresh]);

	return { coins, loading, refresh };
}
