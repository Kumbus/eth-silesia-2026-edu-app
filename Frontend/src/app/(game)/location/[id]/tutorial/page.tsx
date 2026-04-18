'use client';
import { use, useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { ArrowRight, ArrowLeft, BookOpen, Loader2 } from 'lucide-react';
import { useDialogStore } from '@/store/useDialogStore';
import Cookies from 'js-cookie';

interface TheoryStep {
	id: string;
	order: number;
	title: string;
	content: string;
}

export default function TutorialPage({ params }: { params: Promise<{ id: string }> }) {
	const { id } = use(params);
	const router = useRouter();
	const { showDialog, hideDialog } = useDialogStore();

	const [tutorialSteps, setTutorialSteps] = useState<TheoryStep[]>([]);
	const [isLoading, setIsLoading] = useState(true);
	const [isFinishing, setIsFinishing] = useState(false);
	const [currentStepIndex, setCurrentStepIndex] = useState(0);
	const [alreadyPassed, setAlreadyPassed] = useState(false);

	useEffect(() => {
		const fetchTheoryAndProgress = async () => {
			try {
				const token = Cookies.get('access_token');
				const headers = token ? { Authorization: `Bearer ${token}` } : undefined;

				const scenarioRes = await fetch(`http://localhost:8000/api/scenarios/${id}`, { headers });
				if (scenarioRes.ok) {
					const scenarioData = await scenarioRes.json();
					if (scenarioData.progress && scenarioData.progress.theory_passed) {
						setAlreadyPassed(true);
					}
				}

				const res = await fetch(`http://localhost:8000/api/scenarios/${id}/theory`, { headers });
				if (res.ok) {
					const data: TheoryStep[] = await res.json();
					data.sort((a, b) => a.order - b.order); // Upewniamy się że jest ułożone
					setTutorialSteps(data);
				}
			} catch (e) {
				console.error('Failed to fetch theory and progress', e);
			} finally {
				setIsLoading(false);
			}
		};

		fetchTheoryAndProgress();
	}, [id]);

	useEffect(() => {
		if (tutorialSteps.length > 0) {
			showDialog([
				'Witaj w module teoretycznym!',
				"Przeczytaj uważnie każdą stronę. Gdy będziesz gotowy, kliknij 'Następna strona'.",
				'Na końcu czeka na Ciebie mały sprawdzian.',
			]);
		}
		return () => hideDialog();
	}, [tutorialSteps.length, showDialog, hideDialog]);

	const nextStep = () => {
		if (currentStepIndex < tutorialSteps.length - 1) {
			setCurrentStepIndex((prev) => prev + 1);
		}
	};

	const prevStep = () => {
		if (currentStepIndex > 0) {
			setCurrentStepIndex((prev) => prev - 1);
		}
	};

	const finishTutorial = async () => {
		setIsFinishing(true);
		try {
			const token = Cookies.get('access_token');
			await fetch(`http://localhost:8000/api/scenarios/${id}/theory/complete`, {
				method: 'POST',
				headers: token ? { Authorization: `Bearer ${token}` } : {},
			});
		} catch (error) {
			console.error('Błąd podczas kończenia teorii', error);
		} finally {
			setIsFinishing(false);
			router.push(`/location/${id}/quiz`);
		}
	};

	if (isLoading) {
		return (
			<div className='flex-1 flex items-center justify-center'>
				<Loader2 className='w-12 h-12 animate-spin text-blue-500' />
			</div>
		);
	}

	if (tutorialSteps.length === 0) {
		return (
			<div className='flex-1 flex items-center justify-center'>
				<p className='text-zinc-500'>Brak materiałów teoretycznych.</p>
			</div>
		);
	}

	const currentStep = tutorialSteps[currentStepIndex];
	const isLastStep = currentStepIndex === tutorialSteps.length - 1;

	return (
		<div className='flex-1 flex flex-col items-center justify-start p-6 overflow-y-auto pb-24 relative'>
			<div className='max-w-3xl w-full mt-4 sm:mt-8 space-y-6'>
				
				{alreadyPassed && (
					<div className="bg-blue-100 text-blue-800 p-4 rounded-xl font-medium flex items-center gap-3 border-2 border-blue-200 animate-in fade-in duration-300">
						<BookOpen className="text-blue-500 shrink-0" size={24} />
						<p>Przeczytałeś już tę lekcję, ale możesz ją dowolnie przypominać.</p>
					</div>
				)}

				{/* Pasek Postępu Głównego (Teoria) */}
				<div className='w-full bg-slate-200 h-3 rounded-full overflow-hidden mb-8'>
					<div
						className='bg-blue-500 h-full rounded-full transition-all duration-500'
						style={{
							width: `${((currentStepIndex + 1) / tutorialSteps.length) * 100}%`,
						}}></div>
				</div>

				{/* Kontener na treść (stylizowany na notatnik/książkę) */}
				<div className='bg-white p-8 md:p-12 rounded-3xl shadow-xl border-4 border-slate-200 min-h-[400px] flex flex-col relative animate-in fade-in zoom-in-95 duration-300'>
					{/* Wskaźnik małych kroków */}
					<div className='absolute top-0 inset-x-0 h-1 bg-slate-100 rounded-t-3xl overflow-hidden'>
						<div
							className='h-full bg-blue-300 transition-all duration-300'
							style={{
								width: `${((currentStepIndex + 1) / tutorialSteps.length) * 100}%`,
							}}
						/>
					</div>

					<div className='flex items-center gap-3 text-blue-500 mb-6 border-b-2 border-slate-100 pb-4'>
						<BookOpen size={24} />
						<span className='font-bold uppercase tracking-wider text-sm text-slate-500'>
							Strona {currentStepIndex + 1} z {tutorialSteps.length}
						</span>
					</div>

					<h2 className='text-3xl font-extrabold text-slate-800 mb-8 tracking-tight'>
						{currentStep.title}
					</h2>

					<div className='text-black prose prose-slate max-w-none flex-1'>
						{currentStep.content}
					</div>

					{/* Nawigacja Dolna w tutorialu */}
					<div className='mt-12 pt-6 border-t-2 border-slate-100 flex items-center justify-between'>
						<button
							onClick={prevStep}
							disabled={currentStepIndex === 0}
							className={`flex items-center gap-2 px-6 py-3 rounded-xl font-bold transition-all ${
								currentStepIndex === 0
									? 'opacity-0 pointer-events-none'
									: 'bg-slate-100 hover:bg-slate-200 text-slate-600'
							}`}>
							<ArrowLeft size={20} /> Wstecz
						</button>

						{!isLastStep ? (
							<button
								onClick={nextStep}
								className='flex items-center gap-2 bg-blue-100 hover:bg-blue-200 text-blue-700 px-8 py-3 rounded-xl font-bold transition-all shadow-[0_4px_0_rgb(191,219,254)] active:translate-y-1 active:shadow-none'>
								Następna strona <ArrowRight size={20} />
							</button>
						) : (
							<button
								onClick={finishTutorial}
								disabled={isFinishing}
								className={`flex items-center gap-2 bg-slate-800 hover:bg-slate-700 text-white px-8 py-3 rounded-xl font-bold transition-all shadow-[0_4px_0_rgb(30,41,59)] ${
									isFinishing
										? 'opacity-70 cursor-wait'
										: 'active:translate-y-1 active:shadow-none animate-bounce'
								}`}>
								{isFinishing ? 'Zapisywanie...' : 'Przejdź do Quizu'}{' '}
								<ArrowRight size={20} />
							</button>
						)}
					</div>
				</div>
			</div>
		</div>
	);
}
