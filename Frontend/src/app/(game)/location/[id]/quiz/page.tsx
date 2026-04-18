'use client';

import { use, useEffect, useState } from 'react';
import Link from 'next/link';
import { ArrowRight, CheckCircle2, XCircle, Trophy, Loader2 } from 'lucide-react';
import Cookies from 'js-cookie';
import LocationBackground from '@/components/shared/LocationBackground';
import Modal from '@/components/ui/Modal';

interface Answer {
  id: string;
  content: string;
  order: number;
}

interface Question {
  id: string;
  content: string;
  order: number;
  answers: Answer[];
}

interface QuizPageProps {
  params: Promise<{ id: string }>;
}

export default function QuizPage({ params }: QuizPageProps) {
  const { id } = use(params);
  const [quizQuestions, setQuizQuestions] = useState<Question[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const slug = id;

  const [currentIndex, setCurrentIndex] = useState(0);
  const [selectedAnswer, setSelectedAnswer] = useState<number | null>(null);
  const [userAnswers, setUserAnswers] = useState<{ question_id: string; answer_id: string }[]>([]);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [showResults, setShowResults] = useState(false);
  const [hasPassed, setHasPassed] = useState(false);
  const [scoreText, setScoreText] = useState('Odpowiedzi zostały zapisane!');

  const [quizPassedBefore, setQuizPassedBefore] = useState(false);
  const [bestScore, setBestScore] = useState<number | null>(null);

  useEffect(() => {
    const fetchQuizAndProgress = async () => {
      try {
        const token = Cookies.get('access_token');
        const headers = token ? { Authorization: `Bearer ${token}` } : undefined;

        // Pobierz progres scenariusza z api
        const scenarioRes = await fetch(`http://localhost:8000/api/scenarios/${id}`, { headers });
        if (scenarioRes.ok) {
          const scenarioData = await scenarioRes.json();
          if (scenarioData.progress) {
            if (scenarioData.progress.quiz_passed) {
              setQuizPassedBefore(true);
            }
            if (scenarioData.progress.best_quiz_score !== undefined) {
              setBestScore(scenarioData.progress.best_quiz_score);
            }
          }
        }

        const res = await fetch(`http://localhost:8000/api/scenarios/${id}/quiz`, { headers });
        if (res.ok) {
          const data: Question[] = await res.json();
          data.sort((a, b) => a.order - b.order);
          data.forEach(q => q.answers?.sort((a, b) => a.order - b.order));
          setQuizQuestions(data);
        }
      } catch (e) {
        console.error('Failed to fetch quiz details', e);
      } finally {
        setIsLoading(false);
      }
    };

    fetchQuizAndProgress();
  }, [id]);

  const submitQuiz = async (finalAnswers: { question_id: string; answer_id: string }[]) => {
    setIsSubmitting(true);
    try {
      const token = Cookies.get('access_token');
      const res = await fetch(`http://localhost:8000/api/scenarios/${id}/quiz/submit`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify({ answers: finalAnswers }),
      });

      if (res.ok) {
        const result = await res.json();
        if (result.score !== undefined) {
          // W wypadku gdy backend zwróci klucz 'score'
          setScoreText(`${result.score} na 100`);
        }
        if (result.passed !== undefined) {
          setHasPassed(result.passed);
        }
      }
    } catch (error) {
      console.error('Quiz submit error:', error);
    } finally {
      setIsSubmitting(false);
      setShowResults(true);
    }
  };

  const restartQuiz = () => {
    setCurrentIndex(0);
    setUserAnswers([]);
    setSelectedAnswer(null);
    setShowResults(false);
    setHasPassed(false);
  };

  const handleNext = () => {
    if (selectedAnswer === null) return;

    const updatedAnswers = [
      ...userAnswers,
      {
        question_id: currentQuestion.id,
        answer_id: currentQuestion.answers[selectedAnswer].id,
      },
    ];
    setUserAnswers(updatedAnswers);

    if (currentIndex + 1 < quizQuestions.length) {
      setCurrentIndex((prev) => prev + 1);
      setSelectedAnswer(null);
    } else {
      submitQuiz(updatedAnswers);
    }
  };

  if (isLoading) {
    return (
      <div className='relative z-30 flex-1 flex items-center justify-center'>
        <LocationBackground slug={slug} />
        <Loader2 className='w-12 h-12 animate-spin text-purple-500' />
      </div>
    );
  }

  if (quizQuestions.length === 0) {
    return (
      <div className='flex-1 flex items-center justify-center'>
        <p className='text-zinc-500'>Brak materiałów quizowych.</p>
      </div>
    );
  }

  const currentQuestion = quizQuestions[currentIndex];

  return (
    <div className='relative z-50 flex-1 flex flex-col items-center justify-center p-6 overflow-y-auto pb-24'>
      <LocationBackground slug={slug} />
      <Modal className='w-3xl '>

        {!showResults && quizPassedBefore && (
          <div className="bg-emerald-100 text-emerald-800 p-4 rounded-xl font-medium flex items-center gap-3 border-2 border-emerald-200 animate-in fade-in duration-300">
            <CheckCircle2 className="text-emerald-500 shrink-0" size={28} />
            <p>
              Zdałeś ten test za poprzednio uzyskując <strong className="font-extrabold text-emerald-900">{bestScore}%</strong> poprawnych odpowiedzi. Rozwiązujesz sprawdzian dla powtórki wiedzy.
            </p>
          </div>
        )}

        <div className='w-full h-3 rounded-full overflow-hidden'>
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
          <div className='p-8 rounded-3xl'>
            <h2 className='text-2xl font-bold text-slate-800 mb-8 text-center'>
              {currentQuestion.content}
            </h2>

            <div className='space-y-4'>
              {currentQuestion.answers.map((option, index) => {
                let btnClass =
                  'w-full text-left p-4 rounded-xl border-2 font-medium transition-all ';

                btnClass +=
                  selectedAnswer === index
                    ? 'border-purple-500 bg-purple-50 text-purple-900'
                    : 'border-slate-200 hover:border-purple-300 hover:bg-slate-50 text-slate-700';

                return (
                  <button
                    key={option.id}
                    disabled={isSubmitting}
                    onClick={() => setSelectedAnswer(index)}
                    className={btnClass}>
                    <div className='flex items-center justify-between'>
                      <span>{option.content}</span>
                    </div>
                  </button>
                );
              })}
            </div>

            <div className='mt-8 pt-6 border-t border-slate-100 flex justify-end'>
              <button
                onClick={handleNext}
                disabled={selectedAnswer === null || isSubmitting}
                className={`flex items-center gap-2 bg-purple-600 text-white px-8 py-3 rounded-xl font-bold transition-colors ${selectedAnswer === null || isSubmitting
                  ? 'opacity-50 cursor-not-allowed'
                  : 'hover:bg-purple-500'
                  }`}>
                {isSubmitting
                  ? 'Wysyłanie...'
                  : currentIndex + 1 < quizQuestions.length
                    ? 'Dalej'
                    : 'Zakończ quiz'}{' '}
                {!isSubmitting && <ArrowRight size={20} />}
              </button>
            </div>
          </div>
        ) : (
          <div className='bg-white p-10 rounded-3xl shadow-xl border-4 border-slate-200 text-center animate-in zoom-in-95 duration-300'>
            <Trophy size={64} className={`mx-auto mb-6 ${hasPassed ? 'text-yellow-400' : 'text-slate-400'}`} />
            <h2 className='text-3xl font-extrabold text-slate-800 mb-2'>
              {hasPassed ? 'Quiz Ukończony Pomyślnie!' : 'Niestety, quiz niezaliczony.'}
            </h2>
            <p className='text-slate-600 mb-8 text-lg'>
              Twój wynik to:{' '}
              <span className={`font-bold ${hasPassed ? 'text-purple-600' : 'text-red-500'}`}>
                {scoreText}
              </span>
            </p>

            {hasPassed ? (
              <Link
                href={`/location/${id}/task`}
                className='inline-flex items-center gap-2 bg-emerald-500 hover:bg-emerald-400 text-white px-8 py-4 rounded-xl font-bold text-lg shadow-[0_6px_0_rgb(5,150,105)] active:translate-y-1 active:shadow-none transition-all'>
                Zadanie Praktyczne <ArrowRight size={24} />
              </Link>
            ) : (
              <button
                onClick={restartQuiz}
                className='inline-flex items-center gap-2 bg-red-500 hover:bg-red-400 text-white px-8 py-4 rounded-xl font-bold text-lg shadow-[0_6px_0_rgb(220,38,38)] active:translate-y-1 active:shadow-none transition-all'>
                Spróbuj Ponownie <ArrowRight size={24} />
              </button>
            )}
          </div>
        )}
      </Modal>
    </div>
  );
}
