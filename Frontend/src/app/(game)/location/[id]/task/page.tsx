'use client';

import { use, useEffect } from 'react';

import Link from 'next/link';
import { Smartphone, Award } from 'lucide-react';
import { useSmartphoneStore } from '@/store/useSmartphoneStore';
import { useGameStore } from '@/store/useGameStore';
import { useDialogStore } from '@/store/useDialogStore';
import { Button } from '@/components/ui/Button';
import Modal from '@/components/ui/Modal';
import Image from 'next/image';

interface TaskPageProps {
  params: Promise<{ id: string }>;
}

export default function TaskPage({ params }: TaskPageProps) {
  const { id } = use(params);
  const { taskCompleted, togglePhone } = useSmartphoneStore();
  const { showDialog } = useDialogStore();
  const { unlockNextLevel, markModuleAsCompleted } = useGameStore();

  useEffect(() => {
    if (taskCompleted) {
      markModuleAsCompleted(id);

      unlockNextLevel();

      showDialog(
        [
          'Niesamowite! Transakcja przeszła pomyślnie.',
          'Nauczyłeś się właśnie absolutnych podstaw obsługi portfela. Nowa ścieżka na mapie stoi przed Tobą otworem.',
        ],
        'Satoshi'
      );
    }
  }, [taskCompleted, id, markModuleAsCompleted, unlockNextLevel, showDialog]);

  return (
    <div className='flex-1 flex flex-col items-center justify-start p-6 overflow-y-auto pb-24 relative'>

      <div className='max-w-2xl w-full mt-8 space-y-8 text-center relative z-20'>
        <div className='w-full bg-slate-200 h-3 rounded-full overflow-hidden'>
          <div className='bg-emerald-500 w-full h-full rounded-full transition-all duration-500'></div>
        </div>
        <p className='text-right text-sm text-slate-500 font-bold uppercase tracking-wider'>
          Krok 3: Zadanie
        </p>

        <Modal className='p-10 rounded-3xl shadow-xl'>
          {!taskCompleted ? (
            <>
              <div className="flex items-center w-[100%] justify-center p-6">
                <Image src='/images/icons/phone.svg' alt='phone' width={40} height={40} className='rotate-[20deg]' />
              </div>
              <h2 className='text-3xl font-extrabold mb-4'>
                Praktyka czyni mistrza
              </h2>
              <p className='mb-8 text-lg'>
                Otwórz swój wirtualny smartfon, uruchom aplikację i spróbuj
                wykonać testową transakcję.
              </p>

              <Button
                onClick={togglePhone}
                className='w-full sm:w-auto inline-flex items-center justify-center gap-3 bg-emerald-500 text-white px-10 py-5 rounded-2xl font-bold hover:scale-105 transition-all shadow-[0_8px_0_rgb(5,150,105)] active:translate-y-2 active:shadow-none'>
                Otwórz Telefon
              </Button>
            </>
          ) : (
            <>
              <div className='w-24 h-24 bg-yellow-100 rounded-full flex items-center justify-center mx-auto mb-6 animate-bounce'>
                <Award size={50} className='text-yellow-500' />
              </div>
              <h2 className='text-3xl font-extrabold text-slate-800 mb-4'>
                Udało się!
              </h2>
              <p className='text-slate-600 mb-8 text-lg'>
                Wykonałeś zadanie wzorowo. Nowa lokacja na mapie została
                odblokowana!
              </p>

              <Link
                href='/map'
                className='inline-flex items-center justify-center gap-3 bg-yellow-400 text-slate-900 px-10 py-5 rounded-2xl font-bold text-xl hover:bg-yellow-300 transition-all shadow-[0_8px_0_rgb(202,138,4)] active:translate-y-2 active:shadow-none'>
                <img src="/images/icons/map.svg" alt="Mapa" className="w-6 h-6" /> Wróć do Mapy
              </Link>
            </>
          )}
        </Modal>
      </div>
    </div>
  );
}
