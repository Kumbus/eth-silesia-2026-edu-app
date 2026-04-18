"use client";

import { ArrowUpDown, ExternalLink, Loader2, Lock } from "lucide-react";
import SwapPanel from "@/components/dex/modules/SwapPanel";
import { useBalances } from "@/hooks/useBalances";
import { useCoinList } from "@/hooks/useCoinList";
import { usePools } from "@/hooks/usePools";
import { useSmartphoneStore } from "@/store/useSmartphoneStore";

interface MobileDEXProps {
  onOpenFullscreen: () => void;
  onTaskComplete: () => void;
}

export default function MobileDEX({
  onOpenFullscreen,
  onTaskComplete,
}: MobileDEXProps) {
  const { dexUnlocked, scenarioId } = useSmartphoneStore();
  const { coins, loading: coinsLoading, refresh: refreshCoins } = useCoinList();
  const { balances, refreshBalances } = useBalances();
  const { pools, loading: poolsLoading } = usePools();

  const loading = coinsLoading || poolsLoading;

  const handleSwapSuccess = () => {
    refreshCoins();
    refreshBalances();
    if (scenarioId === "defi") {
      setTimeout(() => onTaskComplete(), 1200);
    }
  };

  return (
    <div className="flex-1 bg-[#0d0f14] text-white flex flex-col pt-8 overflow-hidden">
      {/* Header */}
      <div className="px-4 py-3 flex items-center justify-between bg-[#111318]">
        <div className="flex items-center gap-2">
          <div className="w-6 h-6 rounded-full bg-gradient-to-tr from-pink-500 to-violet-600 flex items-center justify-center">
            <ArrowUpDown size={12} className="text-white" />
          </div>
          <span className="font-bold text-sm">EthDEX</span>
        </div>
        <button
          type="button"
          onClick={onOpenFullscreen}
          disabled={!dexUnlocked}
          title={
            dexUnlocked ? "Open fullscreen" : "Unlock after completing a swap"
          }
          className={`flex items-center gap-1 text-xs font-bold px-2 py-1 rounded-lg transition-all ${
            dexUnlocked
              ? "text-violet-400 hover:bg-violet-500/20 cursor-pointer"
              : "text-slate-600 cursor-not-allowed bg-slate-800/40"
          }`}
        >
          {dexUnlocked ? <ExternalLink size={14} /> : <Lock size={14} />}
          {dexUnlocked ? "Exchange" : "Locked"}
        </button>
      </div>

      {/* Swap UI */}
      <div className="flex-1 flex flex-col px-4 py-6 gap-3 overflow-y-auto">
        <p className="text-xs text-slate-500 font-bold uppercase tracking-wider mb-2 text-center">
          Exchange Tokens
        </p>

        {loading ? (
          <div className="flex-1 flex items-center justify-center">
            <Loader2 className="animate-spin text-slate-500" size={32} />
          </div>
        ) : (
          <SwapPanel
            coins={coins}
            balances={balances}
            pools={pools}
            onSwapSuccess={handleSwapSuccess}
          />
        )}
      </div>
    </div>
  );
}
