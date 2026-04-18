'use client';

import { Wallet, TrendingUp } from 'lucide-react';
import { useSmartphoneStore } from '@/store/useSmartphoneStore';

export default function DesktopScreen() {
  const { openApp } = useSmartphoneStore();

  return (
    // Tło ekranu głównego (tapeta)
    <div className='flex-1 bg-gradient-to-b from-blue-900 via-indigo-900 to-slate-900 p-6 pt-16 text-white w-full h-full relative'>
      {/* Siatka aplikacji (4 kolumny jak w iOS/Android) */}
      <div className='grid grid-cols-4 gap-x-4 gap-y-6'>
        {/* Ikona Crypto Wallet */}
        <button
          onClick={() => openApp('CryptoWallet')}
          className='flex flex-col items-center gap-1 group active:opacity-70 transition-opacity'>
          <div className='w-14 h-14 bg-orange-500 rounded-2xl flex items-center justify-center shadow-lg group-hover:scale-105 transition-transform'>
            <Wallet size={28} className='text-white drop-shadow-md' />
          </div>
          <span className='text-[11px] font-medium drop-shadow-md tracking-wide'>
            Portfel
          </span>
        </button>

        {/* Ikona DEX */}
        <button
          onClick={() => openApp('DEX')}
          className='flex flex-col items-center gap-1 group active:opacity-70 transition-opacity'>
          <div className='w-14 h-14 bg-gradient-to-br from-violet-600 to-pink-500 rounded-2xl flex items-center justify-center shadow-lg group-hover:scale-105 transition-transform'>
            <TrendingUp size={28} className='text-white drop-shadow-md' />
          </div>
          <span className='text-[11px] font-medium drop-shadow-md tracking-wide'>
            EthDEX
          </span>
        </button>
      </div>

      {/* Pasek Dock na dole ekranu (opcjonalny, dla lepszego wyglądu) */}
      <div className='absolute bottom-6 inset-x-4 h-20 bg-white/20 backdrop-blur-md rounded-3xl flex items-center justify-around px-4'>
        {/* Atrapy aplikacji w docku */}
        <div className='w-12 h-12 bg-green-500 rounded-xl opacity-50'></div>
        <div className='w-12 h-12 bg-blue-500 rounded-xl opacity-50'></div>
        <div className='w-12 h-12 bg-red-500 rounded-xl opacity-50'></div>
        <div className='w-12 h-12 bg-slate-500 rounded-xl opacity-50'></div>
      </div>
    </div>
  );
}
