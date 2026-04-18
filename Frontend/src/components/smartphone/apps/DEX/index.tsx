'use client';

import { useState, useEffect } from 'react';
import { ArrowUpDown, ExternalLink, Lock, Loader2 } from 'lucide-react';
import { useSmartphoneStore } from '@/store/useSmartphoneStore';
import { useCoinList, type Coin } from '@/hooks/useCoinList';
import { useBalances } from '@/hooks/useBalances';
import { usePools } from '@/hooks/usePools';
import { useDialogStore } from '@/store/useDialogStore';
import Cookies from 'js-cookie'
import NumberDisplay from '@/components/ui/NumberDisplay';
import SwapPanel from '@/components/dex/modules/SwapPanel';
import { findRoute, simulateSwap } from '@/lib/dex-utils';
import TransactionSuccess from '@/components/ui/TransactionSuccess';

interface MobileDEXProps {
  onOpenFullscreen: () => void;
  onTaskComplete: () => void;
}

export default function MobileDEX({ onOpenFullscreen, onTaskComplete }: MobileDEXProps) {
<<<<<<< HEAD
  const { dexUnlocked, scenarioId } = useSmartphoneStore();
  const { coins, loading: coinsLoading, refresh: refreshCoins } = useCoinList();
  const { balances, refreshBalances } = useBalances();
  const { pools, loading: poolsLoading } = usePools();
=======
	const { dexUnlocked, scenarioId } = useSmartphoneStore();
	const { coins, loading: coinsLoading, refresh: refreshCoins } = useCoinList();
	const { balances, refreshBalances } = useBalances();
	const { pools, loading: poolsLoading } = usePools();
	const { showDialog } = useDialogStore();
>>>>>>> 1f1f754126b9287743e8ff151053a3883d063750

  const loading = coinsLoading || poolsLoading;

<<<<<<< HEAD
  const handleSwapSuccess = () => {
    refreshCoins();
    refreshBalances();
    if (scenarioId === 'defi') {
      setTimeout(() => onTaskComplete(), 1200);
    }
  };
=======
	const [fromToken, setFromToken] = useState<Coin | null>(null);
	const [toToken, setToToken] = useState<Coin | null>(null);
	const [fromAmount, setFromAmount] = useState('');
	const [swapped, setSwapped] = useState(false);
	const [swapLoading, setSwapLoading] = useState(false);
	const [error, setError] = useState<string | null>(null);
	const [lastSwapAmount, setLastSwapAmount] = useState('0');
	const [showSuccess, setShowSuccess] = useState(false);
>>>>>>> 1f1f754126b9287743e8ff151053a3883d063750

  const [fromToken, setFromToken] = useState<Coin | null>(null);
  const [toToken, setToToken] = useState<Coin | null>(null);
  const [fromAmount, setFromAmount] = useState('');
  const [swapped, setSwapped] = useState(false);
  const [swapLoading, setSwapLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Auto-select defaults once coins are loaded
  useEffect(() => {
    if (coins.length >= 2 && !fromToken) {
      setFromToken(coins[0]);
      setToToken(coins[1]);
    }
  }, [coins, fromToken]);

  const currentBalance = fromToken ? (balances[fromToken.id] || 0) : 0;
  const isBalanceExceeded = fromAmount ? parseFloat(fromAmount) > currentBalance : false;

  // Reset swapped state when inputs change
  useEffect(() => {
    if (swapped) setSwapped(false);
  }, [fromAmount, fromToken, toToken]);

  const getQuote = (amount: string) => {
    if (!fromToken || !toToken || !amount || parseFloat(amount) <= 0 || pools.length === 0) return '';

    const route = findRoute(pools, fromToken.id, toToken.id);
    if (!route) {
      // Fallback to basic price ratio if no direct pool found (last resort)
      if (fromToken.price && toToken.price) {
        return ((parseFloat(amount) * Number(fromToken.price)) / Number(toToken.price)).toFixed(8);
      }
      return '';
    }

    const { amountOut } = simulateSwap(route, fromToken.id, parseFloat(amount));
    return amountOut.toFixed(8);
  };

  const toAmount = getQuote(fromAmount);
  const exchangeRate = getQuote('1');

  const handleFlip = () => {
    if (!fromToken || !toToken) return;
    const oldFrom = fromToken;
    setFromToken(toToken);
    setToToken(oldFrom);
    setFromAmount(toAmount);
  };

  const handleMax = () => {
    if (currentBalance > 0) {
      setFromAmount(currentBalance.toString());
    }
  };

<<<<<<< HEAD
  const handleSwap = async () => {
    if (!fromToken || !toToken || !fromAmount || parseFloat(fromAmount) <= 0 || isBalanceExceeded || swapLoading) return;
=======
			if (res.ok) {
				setSwapped(true);
				setLastSwapAmount(toAmount);
				setFromAmount('');
				refreshCoins();
				refreshBalances();
				
				setShowSuccess(true);
				
				showDialog(['Wymiana zakończona sukcesem!', `Otrzymałeś ${toAmount} ${toToken?.symbol}.`], 'EthDEX');
				
				// Reset swapped state after 3 seconds
				setTimeout(() => setSwapped(false), 3000);
>>>>>>> 1f1f754126b9287743e8ff151053a3883d063750

    setSwapLoading(true);
    setError(null);

    try {
      const token = Cookies.get('access_token');
      const res = await fetch('http://localhost:8000/api/exchange', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify({
          from_coin_id: fromToken.id,
          to_coin_id: toToken.id,
          from_amount: parseFloat(fromAmount),
        }),
      });

      if (res.ok) {
        setSwapped(true);
        setFromAmount('');
        refreshCoins();
        refreshBalances();

        // Reset swapped state after 3 seconds
        setTimeout(() => setSwapped(false), 3000);

        // Jeśli użytkownik jest w trakcie zadania scenariuszowego
        if (scenarioId === 'defi') {
          setTimeout(() => {
            onTaskComplete();
          }, 1200);
        }
      } else {
        const data = await res.json();
        setError(data.message || 'Błąd transakcji');
      }
    } catch (e) {
      setError('Connection error');
    } finally {
      setSwapLoading(false);
    }
  };

  return (
    <div className='flex-1 bg-[#0d0f14] text-white flex flex-col pt-8 overflow-hidden'>
      {/* Header */}
      <div className='px-4 py-3 flex items-center justify-between border-b border-white/10 bg-[#111318]'>
        <div className='flex items-center gap-2'>
          <div className='w-6 h-6 rounded-full bg-gradient-to-tr from-pink-500 to-violet-600 flex items-center justify-center'>
            <ArrowUpDown size={12} className='text-white' />
          </div>
          <span className='font-bold text-sm'>EthDEX</span>
        </div>
        <button
          onClick={onOpenFullscreen}
          disabled={!dexUnlocked}
          title={dexUnlocked ? 'Otwórz pełny ekran' : 'Odblokuj po wykonaniu swapu'}
          className={`flex items-center gap-1 text-xs font-bold px-2 py-1 rounded-lg transition-all ${dexUnlocked
            ? 'text-violet-400 hover:bg-violet-500/20 border border-violet-500/30'
            : 'text-slate-600 cursor-not-allowed border border-slate-700'
            }`}>
          {dexUnlocked ? <ExternalLink size={14} /> : <Lock size={14} />}
          {dexUnlocked ? 'Exchange' : 'Locked'}
        </button>
      </div>

      {/* Swap UI */}
      <div className='flex-1 flex flex-col px-4 py-6 gap-3 overflow-y-auto'>
        <p className='text-xs text-slate-500 font-bold uppercase tracking-wider mb-2 text-center'>
          Exchange Tokens
        </p>

<<<<<<< HEAD
        {loading ? (
          <div className='flex-1 flex items-center justify-center'>
            <Loader2 className='animate-spin text-slate-500' size={32} />
          </div>
        ) : (
          <SwapPanel coins={coins} balances={balances} pools={pools} onSwapSuccess={handleSwapSuccess} />
        )}
      </div>
    </div>
  );
=======
						{error && <p className='text-[10px] text-red-500 text-center font-bold'>{error}</p>}

						{/* Swap button */}
						<button
							onClick={handleSwap}
							disabled={!fromAmount || parseFloat(fromAmount) <= 0 || swapped || swapLoading || isBalanceExceeded}
							className={`w-full py-4 rounded-2xl font-bold text-base transition-all flex items-center justify-center gap-2 ${
								swapped
									? 'bg-emerald-500 text-white cursor-default'
									: !fromAmount || parseFloat(fromAmount) <= 0 || swapLoading || isBalanceExceeded
									? 'bg-slate-700 text-slate-500 cursor-not-allowed'
									: 'bg-gradient-to-r from-violet-600 to-pink-500 hover:from-violet-500 hover:to-pink-400 text-white shadow-lg shadow-violet-900/40 active:scale-95'
							}`}>
							{swapLoading && <Loader2 size={18} className='animate-spin' />}
							{swapped ? '✅ Swap wykonany!' : swapLoading ? 'Przetwarzanie...' : isBalanceExceeded ? 'Niewystarczające saldo' : 'Swap'}
						</button>
					</>
				)}
			</div>

			{showSuccess && (
				<div className="absolute inset-0 z-50">
					<TransactionSuccess 
						title="Wymiana wykonana"
						amount={lastSwapAmount}
						symbol={toToken?.symbol || ''}
						onClose={() => setShowSuccess(false)}
						dark
					/>
				</div>
			)}
		</div>
	);
>>>>>>> 1f1f754126b9287743e8ff151053a3883d063750
}

