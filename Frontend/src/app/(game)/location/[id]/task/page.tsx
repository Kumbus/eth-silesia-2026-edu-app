'use client';

import { use, useEffect } from 'react';
import Link from 'next/link';
import { Smartphone, CheckCircle2, Award } from 'lucide-react';
import { useSmartphoneStore } from '@/store/useSmartphoneStore';
import { useGameStore } from '@/store/useGameStore';
import { useDialogStore } from '@/store/useDialogStore';
import { useUserStore } from '@/store/useUserStore';
import Cookies from 'js-cookie';

interface TaskPageProps {
	params: Promise<{ id: string }>;
}

export default function TaskPage({ params }: TaskPageProps) {
	const { id } = use(params);
	const { taskCompleted, togglePhone, resetTask } = useSmartphoneStore();
	const { showDialog } = useDialogStore();
	const { unlockNextLevel, markModuleAsCompleted } = useGameStore();
	const { addXp } = useUserStore();

	useEffect(() => {
		// Oczyść stan taskCompleted przy opuszczaniu ekranu z powrotem na Mapę
		return () => resetTask();
	}, [resetTask]);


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

				showDialog(
					[
						'Niesamowite! Udało ci się ukończyć zadanie!',
						'Nowa ścieżka na mapie stoi przed Tobą otworem.',
					],
					'ETH Syrenka'
				);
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
		
		// Na koniec zawsze otwieramy formularz telefonu
		togglePhone();
	};

	return (
		<div className='flex-1 flex flex-col items-center justify-start p-6 overflow-y-auto pb-24 relative'>
			<div className='max-w-2xl w-full mt-8 space-y-8 text-center'>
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

							<Link
								href='/map'
								className='inline-flex items-center justify-center gap-3 bg-yellow-400 text-slate-900 px-10 py-5 rounded-2xl font-bold text-xl hover:bg-yellow-300 transition-all shadow-[0_8px_0_rgb(202,138,4)] active:translate-y-2 active:shadow-none'>
								<CheckCircle2 size={24} /> Wróć do Mapy
							</Link>
						</>
					)}
				</div>
			</div>
		</div>
	);
}
