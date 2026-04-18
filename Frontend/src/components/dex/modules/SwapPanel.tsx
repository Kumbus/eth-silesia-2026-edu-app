'use client';

import { useState, useEffect } from 'react';
import { ArrowUpDown, Loader2 } from 'lucide-react';
import { useDialogStore } from '@/store/useDialogStore';
import Cookies from 'js-cookie';
import { type Coin } from '@/hooks/useCoinList';
import { type LiquidityPool } from '@/hooks/usePools';
import NumberDisplay from '@/components/ui/NumberDisplay';
import { findRoute, simulateSwap } from '@/lib/dex-utils';
import TransactionSuccess from '@/components/ui/TransactionSuccess';

interface SwapPanelProps {
  coins: Coin[];
  balances: Record<string, number>;
  pools: LiquidityPool[];
  onSwapSuccess?: () => void;
}

export default function SwapPanel({ coins, balances, pools, onSwapSuccess }: SwapPanelProps) {
<<<<<<< HEAD
  const [fromToken, setFromToken] = useState<Coin | null>(null);
  const [toToken, setToToken] = useState<Coin | null>(null);
  const [fromAmount, setFromAmount] = useState('');
  const [loading, setLoading] = useState(false);
  const [swapped, setSwapped] = useState(false);
  const [error, setError] = useState<string | null>(null);
=======
	const [fromToken, setFromToken] = useState<Coin | null>(null);
	const [toToken, setToToken] = useState<Coin | null>(null);
	const [fromAmount, setFromAmount] = useState('');
	const [loading, setLoading] = useState(false);
	const [swapped, setSwapped] = useState(false);
	const [error, setError] = useState<string | null>(null);
	const [lastSwapAmount, setLastSwapAmount] = useState('0');
	const [showSuccess, setShowSuccess] = useState(false);
	const { showDialog } = useDialogStore();
>>>>>>> 1f1f754126b9287743e8ff151053a3883d063750

  useEffect(() => {
    if (swapped) setSwapped(false);
  }, [fromAmount, fromToken, toToken]);

  const currentBalance = fromToken ? (balances[fromToken.id] || 0) : 0;
  const isBalanceExceeded = fromAmount ? parseFloat(fromAmount) > currentBalance : false;

  useEffect(() => {
    if (coins.length >= 2 && !fromToken) {
      setFromToken(coins[0]);
      setToToken(coins[1]);
    }
  }, [coins, fromToken]);

  if (!fromToken || !toToken) return <div className='flex items-center justify-center h-32'><Loader2 className='animate-spin text-slate-500' /></div>;

  const getQuote = (amount: string) => {
    if (!fromToken || !toToken || !amount || parseFloat(amount) <= 0 || pools.length === 0) return '';

    const route = findRoute(pools, fromToken.id, toToken.id);
    if (!route) {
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

<<<<<<< HEAD
  const handleMax = () => {
    if (currentBalance > 0) {
      setFromAmount(currentBalance.toString());
    }
  };
=======
			if (res.ok) {
				setSwapped(true);
				setLastSwapAmount(toAmount);
				setFromAmount('');
				onSwapSuccess?.();
				
				setShowSuccess(true);
				
				setTimeout(() => setSwapped(false), 3000);
			} else {
				const data = await res.json();
				setError(data.message || 'Błąd podczas swapa');
			}
		} catch (e) {
			setError('Błąd połączenia z serwerem');
		} finally {
			setLoading(false);
		}
	};
>>>>>>> 1f1f754126b9287743e8ff151053a3883d063750

  const handleSwap = async () => {
    if (!fromToken || !toToken || !fromAmount || parseFloat(fromAmount) <= 0 || isBalanceExceeded || loading) return;

    setLoading(true);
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
        onSwapSuccess?.();
        setTimeout(() => setSwapped(false), 3000);
      } else {
        const data = await res.json();
        setError(data.message || 'Error during swap');
      }
    } catch (e) {
      setError('Connection error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className='flex flex-col gap-1 h-full'>
      <p className='text-slate-400 text-md font-bold uppercase tracking-wider mb-2'>Swap coins</p>

      {/* From */}
      <div className='bg-slate-800/60 rounded-2xl p-4 '>
        <div className='flex items-center justify-between mb-2'>
          <div className='flex items-center gap-2'>
            <div className='w-7 h-7 rounded-full flex items-center justify-center font-bold text-[10px] shrink-0' style={{ backgroundColor: fromToken.color }}>
              {fromToken.symbol.slice(0, 2)}
            </div>
            <select
              value={fromToken.id}
              onChange={e => setFromToken(coins.find(c => c.id === e.target.value) ?? fromToken)}
              className='bg-transparent font-bold text-lg focus:outline-none text-white cursor-pointer'>
              {coins.map(c => <option key={c.id} value={c.id} className='bg-slate-800'>{c.symbol}</option>)}
            </select>
          </div>
          <div className='flex flex-col items-end'>
            <button
              onClick={handleMax}
              className='text-[10px] text-violet-400 font-bold hover:text-violet-300 transition-colors uppercase mt-1'>
              Max: <NumberDisplay value={currentBalance} />
            </button>
          </div>
        </div>
        <input
          type='number'
          placeholder='0.0'
          value={fromAmount}
          onChange={e => {
            const val = e.target.value;
            if (val === '' || parseFloat(val) >= 0) {
              setFromAmount(val);
            }
          }}
          className={`w-full bg-transparent text-right text-2xl font-bold placeholder-slate-600 focus:outline-none block ${isBalanceExceeded ? 'text-red-400' : 'text-white'}`}
        />
        {isBalanceExceeded && (
          <p className='text-[10px] text-red-400 text-right mt-1 font-bold'>Insufficient balance</p>
        )}
      </div>
      <div className='flex items-center justify-center '>
        <button onClick={handleFlip} className=' absolute cursor-pointer self-center w-9 h-9 rounded-full bg-slate-700   flex items-center justify-center transition-colors group'>
          <ArrowUpDown size={15} className='text-slate-400 group-hover:text-violet-400 transition-colors' />
        </button>
      </div>
      {/* To */}
      <div className='bg-slate-800/60 rounded-2xl p-4 '>
        <div className='flex items-center gap-2 mb-2'>
          <div className='w-7 h-7 rounded-full flex items-center justify-center font-bold text-[10px] shrink-0' style={{ backgroundColor: toToken.color }}>
            {toToken.symbol.slice(0, 2)}
          </div>
          <select
            value={toToken.id}
            onChange={e => setToToken(coins.find(c => c.id === e.target.value) ?? toToken)}
            className='bg-transparent font-bold text-lg focus:outline-none text-white cursor-pointer'>
            {coins.map(c => <option key={c.id} value={c.id} className='bg-slate-800'>{c.symbol}</option>)}
          </select>
        </div>
        <p className='w-full text-right text-2xl font-bold text-emerald-400'>{toAmount ? <NumberDisplay value={parseFloat(toAmount)} /> : '0.0'}</p>
      </div>

<<<<<<< HEAD
      {fromAmount && exchangeRate && (
        <div className='bg-slate-800/40 rounded-xl px-4 py-2 text-xs text-slate-400 flex items-center justify-between'>
          <span>Kurs</span>
          <span>
            1 {fromToken.symbol} ≈ {exchangeRate} {toToken.symbol}
          </span>
        </div>
      )}

      {error && <p className='text-[10px] text-red-500 text-center font-bold'>{error}</p>}

      <button
        onClick={handleSwap}
        disabled={!fromAmount || parseFloat(fromAmount) <= 0 || loading || swapped || isBalanceExceeded}
        className={`mt-auto w-full py-4 rounded-2xl font-bold text-base transition-all flex items-center justify-center gap-2 ${swapped
          ? 'bg-emerald-500 text-white cursor-default'
          : !fromAmount || parseFloat(fromAmount) <= 0 || loading || isBalanceExceeded
            ? 'bg-slate-700 text-slate-500 cursor-not-allowed'
            : 'bg-gradient-to-r from-violet-600 to-pink-500 hover:from-violet-500 hover:to-pink-400 text-white shadow-lg shadow-violet-900/40 active:scale-95'
          }`}>
        {loading && <Loader2 size={18} className='animate-spin' />}
        {swapped ? '✅ Swap successful!' : loading ? 'Processing...' : isBalanceExceeded ? 'Insufficient balance' : 'Swap'}
      </button>
    </div>
  );
=======
			<button
				onClick={handleSwap}
				disabled={!fromAmount || parseFloat(fromAmount) <= 0 || loading || swapped || isBalanceExceeded}
				className={`mt-auto w-full py-4 rounded-2xl font-bold text-base transition-all flex items-center justify-center gap-2 ${
					swapped
						? 'bg-emerald-500 text-white cursor-default'
						: !fromAmount || parseFloat(fromAmount) <= 0 || loading || isBalanceExceeded
						? 'bg-slate-700 text-slate-500 cursor-not-allowed'
						: 'bg-gradient-to-r from-violet-600 to-pink-500 hover:from-violet-500 hover:to-pink-400 text-white shadow-lg shadow-violet-900/40 active:scale-95'
				}`}>
				{loading && <Loader2 size={18} className='animate-spin' />}
				{swapped ? '✅ Swap wykonany!' : loading ? 'Przetwarzanie...' : isBalanceExceeded ? 'Niewystarczające saldo' : 'Swap'}
			</button>

			{showSuccess && (
				<div className="absolute inset-0 z-50 bg-[#111318]">
					<TransactionSuccess 
						title="Swap Confirmed"
						amount={lastSwapAmount}
						symbol={toToken?.symbol || ''}
						onClose={() => setShowSuccess(false)}
						compact
						dark
					/>
				</div>
			)}
		</div>
	);
>>>>>>> 1f1f754126b9287743e8ff151053a3883d063750
}
