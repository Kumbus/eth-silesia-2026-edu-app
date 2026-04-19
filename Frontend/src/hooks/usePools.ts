import { useState, useCallback, useEffect } from 'react';
import Cookies from 'js-cookie';

export interface PoolCoin {
	id: string;
	symbol: string;
	name: string;
}

export interface LiquidityPool {
	id: string;
	coin_a: PoolCoin;
	coin_b: PoolCoin;
	reserve_a: number;
	reserve_b: number;
	fee_pct: number;
}

export function usePools() {
	const [pools, setPools] = useState<LiquidityPool[]>([]);
	const [loading, setLoading] = useState(true);

	const refreshPools = useCallback(async () => {
		try {
			const token = Cookies.get('access_token');
			const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/market/pools`, {
				headers: token ? { Authorization: `Bearer ${token}` } : undefined,
			});
			if (res.ok) {
				const data = await res.json();
				setPools(data);
			}
		} catch (e) {
			console.error('Error fetching liquidity pools:', e);
		} finally {
			setLoading(false);
		}
	}, []);

	useEffect(() => {
		refreshPools();
	}, [refreshPools]);

	return { pools, loading, refreshPools };
}
