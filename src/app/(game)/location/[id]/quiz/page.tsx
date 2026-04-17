'use client';

import { use, useState } from 'react';
import Link from 'next/link';
import { ArrowRight, CheckCircle2, XCircle, Trophy } from 'lucide-react';

interface QuizPageProps {
	params: Promise<{ id: string }>;
}

// MOCK DANYCH: W przyszłości pobierzesz to z propsów lub bazy na podstawie 'id' lokacji
const quizQuestions = [
	{
		id: 1,
		text: 'Komu możesz bezpiecznie udostępnić swój klucz prywatny?',
		options: [
			{ id: 0, text: 'Supportowi giełdy.' },
			{ id: 1, text: 'Nikomu. Nigdy go nie udostępniam.', isCorrect: true },
			{ id: 2, text: 'Osobom wysyłającym krypto.' },
		],
	},
	{
		id: 2,
		text: 'Co się stanie, jeśli pomylisz adres portfela podczas wysyłania środków?',
		options: [
			{ id: 0, text: 'Środki wrócą na moje konto po 24 godzinach.' },
			{ id: 1, text: 'Bank cofnie transakcję po zgłoszeniu.' },
			{ id: 2, text: 'Środki przepadną bezpowrotnie.', isCorrect: true },
		],
	},
];

export default function QuizPage({ params }: QuizPageProps) {
	const { id } = use(params);
	const [currentIndex, setCurrentIndex] = useState(0);
	const [selectedAnswer, setSelectedAnswer] = useState<number | null>(null);
	const [isSubmitted, setIsSubmitted] = useState(false);
	const [score, setScore] = useState(0);
	const [showResults, setShowResults] = useState(false);

	const currentQuestion = quizQuestions[currentIndex];

	const handleCheck = () => {
		if (selectedAnswer === null) return;
		setIsSubmitted(true);
		if (currentQuestion.options[selectedAnswer].isCorrect) {
			setScore((prev) => prev + 1);
		}
	};

	const handleNext = () => {
		if (currentIndex + 1 < quizQuestions.length) {
			setCurrentIndex((prev) => prev + 1);
			setSelectedAnswer(null);
			setIsSubmitted(false);
		} else {
			setShowResults(true);
		}
	};

	return (
		<div className='flex-1 flex flex-col items-center justify-start p-6 overflow-y-auto pb-24'>
			<div className='max-w-2xl w-full mt-8 space-y-8'>
				<div className='w-full bg-slate-200 h-3 rounded-full overflow-hidden'>
					<div
						className='bg-purple-500 h-full rounded-full transition-all duration-500'
						style={{
							width: `${showResults ? 100 : 33 + (currentIndex / quizQuestions.length) * 33}%`,
						}}></div>
				</div>
				<p className='text-right text-sm text-slate-500 font-bold uppercase tracking-wider'>
					Krok 2: Quiz{' '}
					{showResults
						? '(Zakończony)'
						: `(${currentIndex + 1}/${quizQuestions.length})`}
				</p>

				{!showResults ? (
					<div className='bg-white p-8 rounded-3xl shadow-lg border-2 border-slate-100'>
						<h2 className='text-2xl font-bold text-slate-800 mb-8 text-center'>
							{currentQuestion.text}
						</h2>

						<div className='space-y-4'>
							{currentQuestion.options.map((option, index) => {
								let btnClass =
									'w-full text-left p-4 rounded-xl border-2 font-medium transition-all ';

								if (!isSubmitted) {
									btnClass +=
										selectedAnswer === index
											? 'border-purple-500 bg-purple-50 text-purple-900'
											: 'border-slate-200 hover:border-purple-300 hover:bg-slate-50 text-slate-700';
								} else {
									if (option.isCorrect) {
										btnClass +=
											'border-emerald-500 bg-emerald-50 text-emerald-900';
									} else if (selectedAnswer === index && !option.isCorrect) {
										btnClass += 'border-red-500 bg-red-50 text-red-900';
									} else {
										btnClass += 'border-slate-200 opacity-50';
									}
								}

								return (
									<button
										key={option.id}
										disabled={isSubmitted}
										onClick={() => setSelectedAnswer(index)}
										className={btnClass}>
										<div className='flex items-center justify-between'>
											<span>{option.text}</span>
											{isSubmitted && option.isCorrect && (
												<CheckCircle2 className='text-emerald-500' />
											)}
											{isSubmitted &&
												selectedAnswer === index &&
												!option.isCorrect && (
													<XCircle className='text-red-500' />
												)}
										</div>
									</button>
								);
							})}
						</div>

						<div className='mt-8 pt-6 border-t border-slate-100 flex justify-end'>
							{!isSubmitted ? (
								<button
									onClick={handleCheck}
									disabled={selectedAnswer === null}
									className='bg-purple-600 disabled:bg-slate-300 text-white px-8 py-3 rounded-xl font-bold transition-colors'>
									Sprawdź
								</button>
							) : (
								<button
									onClick={handleNext}
									className='flex items-center gap-2 bg-slate-800 text-white px-8 py-3 rounded-xl font-bold hover:bg-slate-700 transition-colors'>
									{currentIndex + 1 < quizQuestions.length
										? 'Następne pytanie'
										: 'Zakończ quiz'}{' '}
									<ArrowRight size={20} />
								</button>
							)}
						</div>
					</div>
				) : (
					<div className='bg-white p-10 rounded-3xl shadow-xl border-4 border-slate-200 text-center animate-in zoom-in-95 duration-300'>
						<Trophy size={64} className='text-yellow-400 mx-auto mb-6' />
						<h2 className='text-3xl font-extrabold text-slate-800 mb-2'>
							Quiz Ukończony!
						</h2>
						<p className='text-slate-600 mb-8 text-lg'>
							Twój wynik to:{' '}
							<span className='font-bold text-purple-600'>
								{score} na {quizQuestions.length}
							</span>
						</p>
						<Link
							href={`/location/${id}/task`}
							className='inline-flex items-center gap-2 bg-emerald-500 hover:bg-emerald-400 text-white px-8 py-4 rounded-xl font-bold text-lg shadow-[0_6px_0_rgb(5,150,105)] active:translate-y-1 active:shadow-none transition-all'>
							Zadanie Praktyczne <ArrowRight size={24} />
						</Link>
					</div>
				)}
			</div>
		</div>
	);
}
