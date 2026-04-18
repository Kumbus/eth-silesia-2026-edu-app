import { useState, useCallback, useEffect } from 'react';
import Cookies from 'js-cookie';
import { useUserStore } from '@/store/useUserStore';

export interface BalanceItem {
	coin_id: string;
	symbol: string;
	name: string;
	amount: number;
}

export function useBalances() {
	const [balances, setBalances] = useState<Record<string, number>>({});
	const [loading, setLoading] = useState(true);

	const refreshBalances = useCallback(async () => {
		try {
			const token = Cookies.get('access_token');
			const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/users/me/balance`, {
				headers: token ? { Authorization: `Bearer ${token}` } : undefined,
			});
			if (res.ok) {
				const data = await res.json();
				if (Array.isArray(data)) {
					const balMap: Record<string, number> = {};
					data.forEach((item: any) => {
						balMap[item.coin_id] = parseFloat(item.amount) || 0;
					});
					setBalances(balMap);

					// Sync with global user store (HUD) - find USDC specifically
					const usdcItem = data.find((item: any) => item.symbol === 'USDC');
					if (usdcItem) {
						const usdcAmount = parseFloat(usdcItem.amount);
						if (!isNaN(usdcAmount)) {
							useUserStore.getState().setUserData({ balance: usdcAmount });
						}
					}
				}
			}
		} catch (e) {
			console.error('Error fetching balances:', e);
		} finally {
			setLoading(false);
		}
	}, []);

	useEffect(() => {
		refreshBalances();
	}, [refreshBalances]);

	return { balances, loading, refreshBalances };
}
