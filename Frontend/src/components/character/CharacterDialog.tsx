'use client';

import Image from 'next/image';
import { useDialogStore } from '@/store/useDialogStore';

export default function CharacterDialog() {
  const { isOpen, messages, currentIndex, characterName, advanceDialog, spriteImage } = useDialogStore();

  if (!isOpen || messages.length === 0) return null;

  return (
    <>
      {/* SHADED BACKGROUND (Backdrop) */}
      {/* Added: bg-slate-900/70 (dark background with 70% opacity), backdrop-blur-sm (subtle blur of the game underneath) */}
      <div
        className='fixed inset-0 bg-slate-900/70 z-[9998] cursor-pointer animate-in fade-in duration-300'
        onClick={advanceDialog}
        title='Click to continue'
      />

      {/* Character and dialog container */}
      {/* Positioning changed to flex-row so the large character and speech bubble sit neatly side by side */}
      <div onClick={advanceDialog} className='fixed bottom-0 cursor-pointer right-0 p-4 md:p-12 z-[9999] pointer-events-none flex flex-col md:flex-row items-end justify-center md:justify-end gap-6 animate-in slide-in-from-bottom-12 fade-in duration-500 max-w-7xl mx-auto'>
        {/* Dialog bubble */}
        <div className='w-full md:w-[500px] bg-slate-50 p-6 md:p-8 rounded-3xl border-4 border-slate-200 shadow-2xl relative bg-[red] mb-[170px]'>
          <h3 className='font-extrabold text-yellow-600 mb-2 text-md uppercase tracking-wider'>
            BitBoy
          </h3>

          <p className='text-slate-800 leading-7 text-2xl font-bold'>
            {messages[currentIndex]}
          </p>

          {/* Indicator that the user can click to continue */}
          <div className='absolute bottom-4 right-6 text-sm text-slate-400 font-bold animate-pulse flex items-center gap-2'>
            <span className='text-xl rotate-270'>▼</span>
          </div>

          {/* Bubble tail pointing toward the character (right) */}
          <div className='hidden md:block absolute bottom-8 -right-3 w-6 h-6 bg-slate-50 transform rotate-45'></div>
          {/* Bubble tail for mobile (pointing down) */}
          <div className='md:hidden absolute -bottom-3 left-1/2 -translate-x-1/2 w-6 h-6 bg-slate-50 border-r-4 border-b-4 border-slate-200 transform rotate-45'></div>
        </div>

        {/* Large character rendered with next/image */}
        <div className='w-64 md:w-96 lg:w-[450px] shrink-0 pointer-events-none drop-shadow-[0_20px_20px_rgba(0,0,0,0.5)]'>
          <Image
            src={spriteImage ?? '/images/coin-sprites/1.png'}
            alt='ETH Silesia Character'
            width={1}
            height={1}
            layout='responsive'
            className='w-full h-auto object-contain'
            priority
          />
        </div>
      </div>
    </>
  );
}
