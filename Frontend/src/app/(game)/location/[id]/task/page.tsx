'use client';

import { use, useEffect, useState } from 'react';
import Link from 'next/link';
import { Smartphone, CheckCircle2, Award, Copy, Check } from 'lucide-react';
import { useSmartphoneStore } from '@/store/useSmartphoneStore';
import { useGameStore } from '@/store/useGameStore';
import { useDialogStore } from '@/store/useDialogStore';
import { useUserStore } from '@/store/useUserStore';
import Cookies from 'js-cookie';
import { Button } from '@/components/ui/Button';
import LocationBackground from '@/components/shared/LocationBackground';
import Modal from '@/components/ui/Modal';

interface TaskPageProps {
  params: Promise<{ id: string }>;
}

export default function TaskPage({ params }: TaskPageProps) {
  const { id } = use(params);
  const { taskCompleted, togglePhone, resetTask, setScenarioId } = useSmartphoneStore();
  const slug = id;
  const { showDialog } = useDialogStore();
  const { unlockNextLevel, markModuleAsCompleted } = useGameStore();
  const { addXp } = useUserStore();

  const [alreadyPassed, setAlreadyPassed] = useState(false);
  const [scenarioOrder, setScenarioOrder] = useState<number | null>(null);
  const [copied, setCopied] = useState(false);

  // Demo address to copy for the transfer task
  const DEMO_ADDRESS = '0x742d35Cc6634C0532925a3b8D4C9C2F4e9b7e3F1';

  useEffect(() => {
    // Oczyść stan taskCompleted przy opuszczaniu ekranu z powrotem na Mapę
    return () => resetTask();
  }, [resetTask]);

  useEffect(() => {
    const checkProgress = async () => {
      try {
        const token = Cookies.get('access_token');
        const scenarioRes = await fetch(`http://localhost:8000/api/scenarios/${id}`, {
          headers: token ? { Authorization: `Bearer ${token}` } : {},
        });
        if (scenarioRes.ok) {
          const scenarioData = await scenarioRes.json();
          if (scenarioData.progress && scenarioData.progress.task_passed) {
            setAlreadyPassed(true);
          }
          if (scenarioData.order !== undefined) {
            setScenarioOrder(scenarioData.order);
          }
        }
      } catch (e) { }
    };
    checkProgress();
  }, [id]);

  useEffect(() => {
    if (taskCompleted) {
      const finishScenarioTask = async () => {
        try {
          const token = Cookies.get('access_token');
          const res = await fetch(`http://localhost:8000/api/scenarios/${id}/task/complete`, {
            method: 'POST',
            headers: token ? { Authorization: `Bearer ${token}` } : {},
          });

          if (res.ok) {
            const data = await res.json();
            if (data.xp_gained) {
              addXp(data.xp_gained);
            }
          }
        } catch (e) {
          console.error('Błąd podczas kończenia zadania', e);
        }

        markModuleAsCompleted(id);
        unlockNextLevel();

        // Dla modułu 3 (DEX), SmartphoneModal wyświetla swój dedykowany, bogatszy dialog.
        // Nie chcemy pokazywać dwóch naraz (flicker). 
        // Czekamy aż scenarioOrder się załaduje, żeby mieć pewność.
        if (scenarioOrder !== null && scenarioOrder !== 3) {
          showDialog(
            [
              'Niesamowite! Udało ci się ukończyć zadanie!',
              'Nowa ścieżka na mapie stoi przed Tobą otworem.',
            ],
            'ETH Syrenka'
          );
        }
      };

      finishScenarioTask();
    }
  }, [taskCompleted, id, markModuleAsCompleted, unlockNextLevel, showDialog, addXp]);

  const handleOpenPhone = async () => {
    try {
      const token = Cookies.get('access_token');
      const res = await fetch(`http://localhost:8000/api/scenarios/${id}/task`, {
        headers: token ? { Authorization: `Bearer ${token}` } : {},
      });
      if (res.ok) {
        const data = await res.json();
        // Wyciągamy 'content' z każdego obiektu
        const dialogContents = data.map((item: { content: string }) => item.content);

        if (dialogContents.length > 0) {
          showDialog(dialogContents, 'ETH Syrenka');
        }
      }
    } catch (error) {
      console.error('Błąd pobierania zadań:', error);
    }

    // Rejestrujemy id scenariusza w store - wallet sprawdzi co walidować
    setScenarioId(id);
    togglePhone();
  };

  return (
    <div className='flex-1 flex flex-col items-center justify-center z-20 p-6  overflow-y-auto pb-24 relative'>
      <LocationBackground slug={slug} />
      <Modal>

        {alreadyPassed && !taskCompleted && (
          <div className="bg-emerald-100/80 text-emerald-800 p-4 rounded-xl font-medium flex items-center justify-center gap-3 border-2 border-emerald-200 mb-6 w-full animate-in fade-in zoom-in-95 duration-500">
            <CheckCircle2 className="text-emerald-500 shrink-0" size={24} />
            Masz już zaliczone to zadanie! Powtarzasz je w formie ćwiczeń.
          </div>
        )}

        <div className='w-full bg-slate-200 h-3 rounded-full overflow-hidden'>
          <div className='bg-emerald-500 w-full h-full rounded-full transition-all duration-500'></div>
        </div>
        <p className='text-right text-sm text-slate-500 font-bold uppercase tracking-wider'>
          Krok 3: Zadanie
        </p>

        <div className='bg-white p-10 rounded-3xl shadow-xl border-4 border-slate-200'>
          {!taskCompleted ? (
            <>
              <div className='w-20 h-20 bg-emerald-100 rounded-2xl flex items-center justify-center mx-auto mb-6 transform rotate-12'>
                <Smartphone size={40} className='text-emerald-600' />
              </div>
              <h2 className='text-3xl font-extrabold text-slate-800 mb-4'>
                Praktyka czyni mistrza
              </h2>
              <p className='text-slate-600 mb-8 text-lg'>
                Wykonuj polecenia aby przejść dalej.
              </p>

              {/* Moduł 2: blok z adresem do skopiowania */}
              {scenarioOrder === 2 && (
                <div className='mb-8 text-left'>
                  <p className='text-xs font-bold text-slate-500 uppercase tracking-wider mb-2'>
                    📬 Adres do wysłania ETH
                  </p>
                  <div className='flex items-center gap-2 bg-slate-50 border-2 border-slate-200 rounded-xl p-3'>
                    <code className='flex-1 text-xs font-mono text-slate-700 break-all'>
                      {DEMO_ADDRESS}
                    </code>
                    <button
                      onClick={async () => {
                        await navigator.clipboard.writeText(DEMO_ADDRESS);
                        setCopied(true);
                        setTimeout(() => setCopied(false), 2000);
                      }}
                      title='Kopiuj adres'
                      className={`shrink-0 flex items-center gap-1 px-3 py-2 rounded-lg text-xs font-bold transition-all ${copied
                        ? 'bg-emerald-100 text-emerald-700 border-2 border-emerald-200'
                        : 'bg-white text-slate-600 border-2 border-slate-200 hover:border-blue-300 hover:text-blue-600'
                        }`}>
                      {copied ? <><Check size={14} /> Skopiowano!</> : <><Copy size={14} /> Kopiuj</>}
                    </button>
                  </div>
                  <p className='text-xs text-slate-400 mt-2 font-medium'>
                    💡 Skopiuj adres, a następnie otwórz telefon i wklej go w portfelu.
                  </p>
                </div>
              )}

              <button
                onClick={handleOpenPhone}
                className='w-full sm:w-auto inline-flex items-center justify-center gap-3 bg-emerald-500 text-white px-10 py-5 rounded-2xl font-bold hover:scale-105 transition-all shadow-[0_8px_0_rgb(5,150,105)] active:translate-y-2 active:shadow-none'>
                Otwórz Telefon
              </button>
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

              <Button
                onClick={togglePhone}
                className='w-full sm:w-auto inline-flex items-center justify-center gap-3 bg-emerald-500 text-white px-10 py-5 rounded-2xl font-bold hover:scale-105 transition-all shadow-[0_8px_0_rgb(5,150,105)] active:translate-y-2 active:shadow-none'>
                Otwórz Telefon
              </Button>
            </>
          )}
        </div>


      </Modal>
    </div >
  );
}
