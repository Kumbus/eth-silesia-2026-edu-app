'use client';
import { use, useEffect, useState } from 'react';
import Link from 'next/link';
import { ArrowRight, ArrowLeft, BookOpen } from 'lucide-react';
import { useDialogStore } from '@/store/useDialogStore';

// --- MOCK DANYCH: W przyszłości pobierzesz to z bazy na podstawie 'id' ---
const tutorialSteps = [
	{
		title: 'Klucz publiczny i prywatny',
		content: (
			<>
				<p className='text-slate-600 mb-4 text-lg'>
					Pomyśl o swoim <strong>kluczu publicznym</strong> jak o numerze konta
					bankowego. Możesz go bezpiecznie udostępniać innym, aby mogli wysyłać
					Ci środki. Zazwyczaj ma postać długiego ciągu znaków (np.{' '}
					<code>0x71C...</code>).
				</p>
				<div className='bg-blue-50 p-4 rounded-xl border border-blue-200 mt-6'>
					<p className='text-sm text-blue-800 font-medium'>
						💡 Klucz publiczny jest generowany na podstawie klucza prywatnego,
						ale proces ten działa tylko w jedną stronę.
					</p>
				</div>
			</>
		),
	},
	{
		title: 'Twoja największa tajemnica',
		content: (
			<>
				<p className='text-slate-600 mb-4 text-lg'>
					Z kolei <strong>klucz prywatny</strong> (lub fraza seed) to Twój
					najwyższy poziom dostępu – jak PIN do bankomatu i hasło do banku w
					jednym.
				</p>
				<p className='text-red-600 font-bold mb-4 bg-red-50 p-4 rounded-xl border border-red-200'>
					Nigdy, pod żadnym pozorem, nie podawaj go nikomu. Nawet obsłudze
					portfela!
				</p>
				<p className='text-slate-600 text-lg'>
					Kto posiada klucz prywatny, ten ma pełną kontrolę nad środkami.
				</p>
			</>
		),
	},
	{
		title: 'Złota zasada blockchaina',
		content: (
			<>
				<p className='text-slate-600 mb-4 text-lg'>
					Transakcje w sieci blockchain są{' '}
					<strong>całkowicie nieodwracalne</strong>.
				</p>
				<ul className='list-disc list-inside text-slate-600 text-lg space-y-2 mb-6'>
					<li>Nie ma banku, do którego można zadzwonić i anulować przelew.</li>
					<li>
						Jeśli wyślesz środki na zły adres (choćby pomylisz jedną literkę),
						przepadną one bezpowrotnie.
					</li>
				</ul>
				<p className='text-slate-800 font-bold text-xl text-center mt-8'>
					Zawsze sprawdzaj adres portfela przynajmniej dwa razy!
				</p>
			</>
		),
	},
];

export default function TutorialPage({ id }: { id: string }) {
	const { showDialog, hideDialog } = useDialogStore();

	// Stan śledzący aktualny krok tutoriala
	const [currentStepIndex, setCurrentStepIndex] = useState(0);

	useEffect(() => {
		// Odpalamy dialog na start (możesz też odpalać różne dialogi w zależności od currentStepIndex!)
		showDialog([
			'Witaj w pierwszym module teoretycznym!',
			"Przeczytaj uważnie każdą stronę. Gdy będziesz gotowy, kliknij 'Następna strona'.",
			'Na końcu czeka na Ciebie mały sprawdzian.',
		]);

		return () => hideDialog();
	}, [showDialog, hideDialog]);

	// Funkcje nawigacyjne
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

	const currentStep = tutorialSteps[currentStepIndex];
	const isLastStep = currentStepIndex === tutorialSteps.length - 1;

	return (
		<div className='flex-1 flex flex-col items-center justify-start p-6 overflow-y-auto pb-24 relative'>
			<div className='max-w-3xl w-full mt-4 sm:mt-8 space-y-6'>
				{/* Pasek Postępu Głównego (Teoria) */}
				<div className='w-full bg-slate-200 h-3 rounded-full overflow-hidden mb-8'>
					<div className='bg-blue-500 w-1/3 h-full rounded-full transition-all duration-500'></div>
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

					<div className='prose prose-slate max-w-none flex-1'>
						{currentStep.content}
					</div>

					{/* Nawigacja Dolna w tutorialu */}
					<div className='mt-12 pt-6 border-t-2 border-slate-100 flex items-center justify-between'>
						<button
							onClick={prevStep}
							disabled={currentStepIndex === 0}
							className={`flex items-center gap-2 px-6 py-3 rounded-xl font-bold transition-all ${
								currentStepIndex === 0
									? 'opacity-0 pointer-events-none' // Ukrywamy przycisk powrotu na pierwszej stronie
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
							<Link
								href={`/location/${id}/quiz`}
								className='flex items-center gap-2 bg-slate-800 hover:bg-slate-700 text-white px-8 py-3 rounded-xl font-bold transition-all shadow-[0_4px_0_rgb(30,41,59)] active:translate-y-1 active:shadow-none animate-bounce'>
								Przejdź do Quizu <ArrowRight size={20} />
							</Link>
						)}
					</div>
				</div>
			</div>
		</div>
	);
}
