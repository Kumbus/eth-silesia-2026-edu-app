import { type LiquidityPool } from '@/hooks/usePools';

/**
 * Constant-product AMM formula: amountOut = (reserveOut * amountInNet) / (reserveIn + amountInNet)
 */
export function getAmmOut(
	amountIn: number,
	reserveIn: number,
	reserveOut: number,
	feePct: number
): { amountOut: number; fee: number } {
	const fee = amountIn * feePct;
	const amountInNet = amountIn - fee;
	const amountOut = (reserveOut * amountInNet) / (reserveIn + amountInNet);
	return { amountOut, fee };
}

/**
 * Breadth-First Search to find the shortest path between two coins in the liquidity pool graph.
 */
export function findRoute(
	pools: LiquidityPool[],
	fromCoinId: string,
	toCoinId: string
): LiquidityPool[] | null {
	const graph: Record<string, LiquidityPool[]> = {};

	for (const pool of pools) {
		if (!graph[pool.coin_a.id]) graph[pool.coin_a.id] = [];
		if (!graph[pool.coin_b.id]) graph[pool.coin_b.id] = [];
		graph[pool.coin_a.id].push(pool);
		graph[pool.coin_b.id].push(pool);
	}

	const queue: Array<[string, LiquidityPool[]]> = [[fromCoinId, []]];
	const visited = new Set<string>([fromCoinId]);

	while (queue.length > 0) {
		const [currentId, path] = queue.shift()!;

		const neighbors = graph[currentId] || [];
		for (const pool of neighbors) {
			const nextId = pool.coin_a.id === currentId ? pool.coin_b.id : pool.coin_a.id;
			const newPath = [...path, pool];

			if (nextId === toCoinId) {
				return newPath;
			}

			if (!visited.has(nextId)) {
				visited.add(nextId);
				queue.push([nextId, newPath]);
			}
		}
	}

	return null;
}

/**
 * Simulates a multi-hop swap through a given route.
 */
export function simulateSwap(
	route: LiquidityPool[],
	fromCoinId: string,
	amountIn: number
): { amountOut: number; totalFee: number } {
	let currentAmount = amountIn;
	let currentCoinId = fromCoinId;
	let totalFee = 0;

	for (const pool of route) {
		const isFromA = pool.coin_a.id === currentCoinId;
		const reserveIn = Number(isFromA ? pool.reserve_a : pool.reserve_b);
		const reserveOut = Number(isFromA ? pool.reserve_b : pool.reserve_a);
		const feePct = Number(pool.fee_pct);

		const { amountOut, fee } = getAmmOut(currentAmount, reserveIn, reserveOut, feePct);
		
		currentAmount = amountOut;
		currentCoinId = isFromA ? pool.coin_b.id : pool.coin_a.id;
		totalFee += fee;
	}

	return { amountOut: currentAmount, totalFee };
}
