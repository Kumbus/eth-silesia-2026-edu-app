'use client';

import { useState, useMemo, useEffect, useCallback, useRef } from 'react';
import { ArrowUpDown, X, TrendingUp, TrendingDown, Loader2 } from 'lucide-react';
import Cookies from 'js-cookie';

import { useCoinList, type Coin } from '@/hooks/useCoinList';
import { useBalances } from '@/hooks/useBalances';
import { usePools } from '@/hooks/usePools';
import NumberDisplay from '@/components/ui/NumberDisplay';
import { fetchApi } from '@/lib/api';

import {
  TradeRecord,
  UserExchange,
  MarketEvent,
  REAL_MIN_IN_MS,
  buildCandles
} from './types';

// Modules
import CandlestickChart from './modules/CandlestickChart';
import SwapPanel from './modules/SwapPanel';
import MarketNews from './modules/MarketNews';
import UserLedger from './modules/UserLedger';

interface FullscreenDEXProps {
  onClose: () => void;
  onSwapSuccess?: () => void;
}

export default function FullscreenDEX({ onClose, onSwapSuccess }: FullscreenDEXProps) {
  const { coins, loading: coinsLoading, refresh: refreshCoins } = useCoinList();
  const { balances, refreshBalances } = useBalances();
  const { pools, loading: poolsLoading } = usePools();

  const [visible, setVisible] = useState(false);
  useEffect(() => { setTimeout(() => setVisible(true), 10); }, []);

  const handleClose = () => {
    setVisible(false);
    setTimeout(() => onClose(), 300);
  };

  const [selectedCoin, setSelectedCoin] = useState<Coin | null>(null);
  const [trades, setTrades] = useState<TradeRecord[]>([]);
  const [activeTab, setActiveTab] = useState<'chart' | 'history'>('chart');

  // --- MARKET EVENTS LOGIC ---
  const [events, setEvents] = useState<MarketEvent[]>([]);
  const [eventPage, setEventPage] = useState(1);
  const [hasMoreEvents, setHasMoreEvents] = useState(true);
  const [loadingEvents, setLoadingEvents] = useState(false);
  const eventsLoadingRef = useRef(false);

  const fetchEvents = useCallback(async (page: number, append = true) => {
    if (eventsLoadingRef.current) return;
    eventsLoadingRef.current = true;
    setLoadingEvents(true);
    try {
      const res = await fetchApi(`/api/events?page=${page}&page_size=10`) as Response;
      if (res.ok) {
        const data = await res.json();
        if (Array.isArray(data)) {
          if (append) {
            setEvents(prev => {
              const existingIds = new Set(prev.map(e => e.id));
              const uniqueNew = data.filter(e => !existingIds.has(e.id));
              return [...prev, ...uniqueNew].sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime());
            });
          } else {
            setEvents(prev => {
              const existingIds = new Set(prev.map(e => e.id));
              const uniqueNew = data.filter(e => !existingIds.has(e.id));
              return [...uniqueNew, ...prev].sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime());
            });
          }
          setHasMoreEvents(data.length === 10);
        }
      }
    } catch (e) {
      console.error('Błąd pobierania eventów:', e);
    } finally {
      setLoadingEvents(false);
      eventsLoadingRef.current = false;
    }
  }, []);

  useEffect(() => {
    fetchEvents(1);
    const pollInterval = setInterval(() => fetchEvents(1, false), 10000);
    return () => clearInterval(pollInterval);
  }, [fetchEvents]);

  useEffect(() => {
    if (eventPage > 1) fetchEvents(eventPage, true);
  }, [eventPage, fetchEvents]);

  const eventObserver = useRef<IntersectionObserver | null>(null);
  const lastEventRef = useCallback((node: HTMLDivElement | null) => {
    if (loadingEvents || !hasMoreEvents) return;
    if (eventObserver.current) eventObserver.current.disconnect();
    eventObserver.current = new IntersectionObserver(entries => {
      if (entries[0].isIntersecting) setEventPage(prev => prev + 1);
    });
    if (node) eventObserver.current.observe(node);
  }, [loadingEvents, hasMoreEvents]);

  // --- GLOBAL TRADES FETCHING (For Chart) ---
  const fetchTrades = useCallback(async () => {
    try {
      const token = Cookies.get('access_token');
      const res = await fetch('http://localhost:8000/api/exchange/history/all', {
        headers: token ? { Authorization: `Bearer ${token}` } : undefined,
      });
      if (res.ok) {
        const data = await res.json();
        if (Array.isArray(data)) setTrades(data);
      }
    } catch (e) { console.error('Błąd pobierania historii transakcji:', e); }
  }, []);

  useEffect(() => {
    fetchTrades();
    const interval = setInterval(fetchTrades, 5000);
    return () => clearInterval(interval);
  }, [fetchTrades]);

  // --- USER HISTORY LOGIC ---
  const [historyTrades, setHistoryTrades] = useState<UserExchange[]>([]);
  const [historyPage, setHistoryPage] = useState(1);
  const [hasMoreHistory, setHasMoreHistory] = useState(true);
  const [loadingHistory, setLoadingHistory] = useState(false);
  const loadingRef = useRef(false);

  const fetchHistory = useCallback(async (page: number, append = true) => {
    if (loadingRef.current) return;
    loadingRef.current = true;
    setLoadingHistory(true);
    try {
      const token = Cookies.get('access_token');
      const res = await fetch(`http://localhost:8000/api/exchange/history?page=${page}&page_size=10`, {
        headers: token ? { Authorization: `Bearer ${token}` } : undefined,
      });
      if (res.ok) {
        const data = await res.json();
        if (Array.isArray(data)) {
          if (append) {
            setHistoryTrades(prev => {
              const ids = new Set(prev.map(t => t.id));
              const unique = data.filter(t => !ids.has(t.id));
              return [...prev, ...unique];
            });
          } else { setHistoryTrades(data); }
          setHasMoreHistory(data.length === 10);
        }
      }
    } catch (e) { console.error('Błąd history:', e); }
    finally {
      setLoadingHistory(false);
      loadingRef.current = false;
    }
  }, []);

  useEffect(() => {
    if (activeTab === 'history' && historyTrades.length === 0) fetchHistory(1);
  }, [activeTab, fetchHistory, historyTrades.length]);

  useEffect(() => {
    if (activeTab === 'history' && historyPage > 1) fetchHistory(historyPage, true);
  }, [historyPage, activeTab, fetchHistory]);

  const historyObserver = useRef<IntersectionObserver | null>(null);
  const lastHistoryRef = useCallback((node: HTMLDivElement | null) => {
    if (loadingHistory || !hasMoreHistory) return;
    if (historyObserver.current) historyObserver.current.disconnect();
    historyObserver.current = new IntersectionObserver(entries => {
      if (entries[0].isIntersecting) setHistoryPage(prev => prev + 1);
    });
    if (node) historyObserver.current.observe(node);
  }, [loadingHistory, hasMoreHistory]);

  const handleSwapSuccess = () => {
    refreshCoins();
    fetchTrades();
    refreshBalances();
    fetchHistory(1, false);
    onSwapSuccess?.();
  };

  // Metrics and Candles
  const coinMetrics = useMemo(() => {
    const now = Date.now();
    const windowStart = now - REAL_MIN_IN_MS;
    return coins.map(coin => {
      const relevant = trades.filter(t => t.from_coin.id === coin.id || t.to_coin.id === coin.id);
      const recent = relevant.filter(t => new Date(t.created_at).getTime() > windowStart);
      const older = relevant.filter(t => new Date(t.created_at).getTime() <= windowStart).sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime());
      let change = 0;
      if (recent.length > 0) {
        const currentPrice = Number(coin.price);
        const baselineTrade = older[0] || recent[recent.length - 1];
        const baselinePrice = baselineTrade.from_coin.id === coin.id
          ? Number(baselineTrade.to_amount) / Number(baselineTrade.from_amount)
          : Number(baselineTrade.from_amount) / Number(baselineTrade.to_amount);
        if (baselinePrice > 0) change = ((currentPrice - baselinePrice) / baselinePrice) * 100;
      }
      return { ...coin, simulatedChange: change };
    }).sort((a, b) => Number(b.price) - Number(a.price));
  }, [coins, trades]);

  const candles = useMemo(() => {
    if (!selectedCoin) return [];
    return buildCandles(trades, selectedCoin.symbol, coins);
  }, [trades, selectedCoin, coins]);

  useEffect(() => {
    if (coins.length > 0 && !selectedCoin) setSelectedCoin(coins[0]);
  }, [coins, selectedCoin]);


  return (
    <div className={`fixed w-[calc(100vw-250px)] left-0 right-0 m-auto bottom-0 rounded-t-3xl ring-8 ring-[#222] z-[200] bg-[#0d0f14] text-white flex flex-col overflow-hidden transition-transform duration-300 ${visible ? 'translate-y-0' : 'translate-y-full'}`} >
      <button onClick={handleClose} className='absolute top-3 right-4 text-slate-400 hover:text-white z-50'>
        <X size={20} />
      </button>
      {/* Top Bar */}
      {/*<div className='flex items-center justify-between px-6 py-3 border-b border-white/10 bg-[#111318] shrink-0'>
        <div className='flex items-center gap-3'>
          <div className='w-8 h-8 rounded-xl bg-gradient-to-br from-violet-600 to-pink-500 flex items-center justify-center'>
            <ArrowUpDown size={16} />
          </div>
          <span className='font-extrabold text-lg tracking-tight'>EthDEX</span>
          <span className='text-xs bg-violet-500/20 text-violet-400 border border-violet-500/30 px-2 py-0.5 rounded-full font-bold'>PRO</span>
        </div>
        <div className='flex items-center gap-4 text-xs text-slate-400'>
          <span>Ethereum Mainnet</span>
          <div className='w-2 h-2 rounded-full bg-green-400 animate-pulse' />
          <button onClick={onClose} className='text-slate-400 hover:text-white transition-colors ml-2'>
            <X size={20} />
          </button>
        </div>
      </div>*/}

      {/* Content Body */}
      <div className='flex-1 flex overflow-hidden'>
        <MarketNews
          events={events}
          loading={loadingEvents}
          hasMore={hasMoreEvents}
          lastEventRef={lastEventRef}
        />

        {/* Center: Market Dashboard */}
        <div className='flex-1 flex flex-col overflow-hidden px-[20px]'>
          <div className='px-6 py-4 flex items-center justify-between shrink-0'>
            <div className='flex items-center gap-6'>
              <button onClick={() => setActiveTab('chart')} className={`text-md uppercase font-bold flex items-center gap-2 px-3 py-1 rounded-lg transition-colors ${activeTab === 'chart' ? 'bg-violet-500/10 text-white' : 'text-white hover:text-slate-300'}`}>
                Market & Charts
              </button>
              <button onClick={() => setActiveTab('history')} className={`text-md uppercase font-bold flex items-center gap-2 px-3 py-1 rounded-lg transition-colors ${activeTab === 'history' ? 'bg-violet-500/10 text-white' : 'text-slate-500 hover:text-slate-300'}`}>
                <ArrowUpDown size={16} className={activeTab === 'history' ? 'text-violet-400' : ''} /> Your History
              </button>
            </div>
          </div>

          {activeTab === 'chart' ? (
            <>
              <div className='grid grid-cols-[2fr_1fr_1fr_1fr] px-4 py-2 text-xs font-bold text-slate-500 uppercase tracking-wider '>
                <span>#  Token</span><span className='text-right'>Price</span><span className='text-right'>24h %</span><span className='text-right'>Balance</span>
              </div>
              <div className='overflow-y-auto max-h-64 divide-y divide-white/5 shrink-0 bg-[#111318]/20'>
                {coinsLoading ? <div className='p-8 flex justify-center'><Loader2 className='animate-spin text-slate-500' /></div> : coinMetrics.map((coin, idx) => (
                  <div key={coin.id} onClick={() => setSelectedCoin(coin)} className={`grid grid-cols-[2fr_1fr_1fr_1fr] px-4 py-3 cursor-pointer border-none rounded-2xl transition-colors text-sm ${selectedCoin?.id === coin.id ? 'bg-violet-500/10 ' : 'hover:bg-white/5'}`}>
                    <div className='flex items-center gap-2'>
                      <span className='text-slate-600 w-5 text-lg font-bold'>{idx + 1}</span>
                      <div className='w-10  h-10 rounded-xl flex items-center justify-center font-bold text-lg' style={{ backgroundColor: coin.color + '33', color: coin.color }}>{coin.symbol.slice(0, 2)}</div>
                      <div><p className='font-bold ml-2 text-lg text-white'>{coin.symbol}</p></div>
                    </div>
                    <span className='text-right font-mono font-bold self-center text-lg'><NumberDisplay value={coin.price} prefix="$" /></span>
                    <span className={`text-right font-bold self-center flex text-lg items-center justify-end gap-1 ${coin.simulatedChange >= 0 ? 'text-emerald-400' : 'text-red-400'}`}>

                      {coin.simulatedChange >= 0 ? '+' : ''}{coin.simulatedChange.toFixed(2)}%
                    </span>
                    <span className='text-right font-bold text-lg text-slate-400 self-center'>{(balances && balances[coin.id] != null) ? <NumberDisplay value={balances[coin.id]} /> : '—'}</span>
                  </div>
                ))}
              </div>
              <div className='flex-1 p-4 flex flex-col overflow-hidden'>
                {selectedCoin ? (
                  <div className='flex-1 mb-4 bg-black/20 rounded-2xl p-4 relative group shadow-inner'>
                    <CandlestickChart candles={candles} />
                    <div className='absolute bottom-4 pb-0 pl-4 pb-3 text-lg font-black'>
                      {selectedCoin.symbol} / USDC
                    </div>
                  </div>
                ) : <div className='flex-1 flex items-center justify-center'><Loader2 className='animate-spin text-slate-600' /></div>}
              </div>
            </>
          ) : (
            <UserLedger
              trades={historyTrades}
              loading={loadingHistory}
              hasMore={hasMoreHistory}
              lastHistoryRef={lastHistoryRef}
            />
          )}
        </div>

        {/* Right: Swap Panel */}
        <aside className='w-80 shrink-0 bg-[#141414] p-5 overflow-y-auto'>
          <SwapPanel coins={coins} balances={balances} pools={pools} onSwapSuccess={handleSwapSuccess} />
        </aside>
      </div>
    </div>
  );
}
