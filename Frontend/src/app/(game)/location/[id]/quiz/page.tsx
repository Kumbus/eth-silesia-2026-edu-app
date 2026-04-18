"use client";

import Cookies from "js-cookie";
import { ArrowRight, Loader2 } from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import { use, useEffect, useState } from "react";
import LocationBackground from "@/components/shared/LocationBackground";
import Modal from "@/components/ui/Modal";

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
  const [userAnswers, setUserAnswers] = useState<
    { question_id: string; answer_id: string }[]
  >([]);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [showResults, setShowResults] = useState(false);
  const [hasPassed, setHasPassed] = useState(false);
  const [scoreText, setScoreText] = useState("Your answers have been saved!");

  const [_quizPassedBefore, setQuizPassedBefore] = useState(false);
  const [_bestScore, setBestScore] = useState<number | null>(null);

  useEffect(() => {
    const fetchQuizAndProgress = async () => {
      try {
        const token = Cookies.get("access_token");
        const headers = token
          ? { Authorization: `Bearer ${token}` }
          : undefined;

        // Fetch scenario progress from the API
        const scenarioRes = await fetch(
          `http://localhost:8000/api/scenarios/${id}`,
          { headers },
        );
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

        const res = await fetch(
          `http://localhost:8000/api/scenarios/${id}/quiz`,
          { headers },
        );
        if (res.ok) {
          const data: Question[] = await res.json();
          data.sort((a, b) => a.order - b.order);
          data.forEach((q) => {
            q.answers?.sort((a, b) => a.order - b.order);
          });
          setQuizQuestions(data);
        }
      } catch (e) {
        console.error("Failed to fetch quiz details", e);
      } finally {
        setIsLoading(false);
      }
    };

    fetchQuizAndProgress();
  }, [id]);

  const submitQuiz = async (
    finalAnswers: { question_id: string; answer_id: string }[],
  ) => {
    setIsSubmitting(true);
    try {
      const token = Cookies.get("access_token");
      const res = await fetch(
        `http://localhost:8000/api/scenarios/${id}/quiz/submit`,
        {
          method: "POST",
          headers: { 
            "Content-Type": "application/json",
            ...(token ? { Authorization: `Bearer ${token}` } : {}),
          },
          body: JSON.stringify({ answers: finalAnswers }),
        },
      );

      if (res.ok) {
        const result = await res.json();
        if (result.score !== undefined) {
          // When the backend returns the 'score' key
          setScoreText(`${result.score} out of 100`);
        }
        if (result.passed !== undefined) {
          setHasPassed(result.passed);
        }
      }
    } catch (error) {
      console.error("Quiz submit error:", error);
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
      <div className="relative z-30 flex-1 flex items-center justify-center">
        <LocationBackground slug={slug} />
        <Loader2 className="w-12 h-12 animate-spin text-purple-500" />
      </div>
    );
  }

  if (quizQuestions.length === 0) {
    return (
      <div className="flex-1 flex items-center justify-center">
        <p className="text-zinc-500">No quiz materials available.</p>
      </div>
    );
  }

  const currentQuestion = quizQuestions[currentIndex];

  return (
    <div className="relative z-50 flex-1 flex flex-col items-center justify-center p-6 overflow-y-auto pb-24">
      <LocationBackground slug={slug} />
      <Modal className="w-3xl ">
        {/* !showResults && quizPassedBefore && (
          <div className="bg-emerald-100 text-emerald-800 p-4 rounded-xl font-medium flex items-center gap-3 border-2 border-emerald-200 animate-in fade-in duration-300">
            <CheckCircle2 className="text-emerald-500 shrink-0" size={28} />
            <p>
              You passed this test previously with <strong className="font-extrabold text-emerald-900">{bestScore}%</strong> correct answers. You are retaking it for review.
            </p>
          </div>
        )*/}

        <div className="w-full h-3 rounded-full overflow-hidden">
          <div
            className="bg-purple-500 h-full rounded-full transition-all duration-500"
            style={{
              width: `${showResults ? 100 : 33 + (currentIndex / quizQuestions.length) * 33}%`,
            }}
          ></div>
        </div>

        {!showResults ? (
          <div className="p-8 rounded-3xl">
            <h2 className="text-2xl font-bold text-white mb-8 text-center">
              {currentQuestion.content}
            </h2>

            <div className="space-y-4">
              {currentQuestion.answers.map((option, index) => {
                let btnClass =
                  "w-full text-left p-4 rounded-xl text-lg border-2 font-bold transition-all ";

                btnClass +=
                  selectedAnswer === index
                    ? "bg-purple-50 text-black"
                    : "text-white border-0";

                return (
                  <button
                    key={option.id}
                    type="button"
                    disabled={isSubmitting}
                    onClick={() => setSelectedAnswer(index)}
                    className={btnClass}
                  >
                    <div className="flex items-center justify-between">
                      <span>{option.content}</span>
                    </div>
                  </button>
                );
              })}
            </div>

            <div className="mt-8 pt-6 flex justify-end">
              <button
                type="button"
                onClick={handleNext}
                disabled={selectedAnswer === null || isSubmitting}
                className={`flex items-center gap-2 cursor-pointer bg-white text-black text-lg px-8 py-3 rounded-xl font-bold transition-colors ${
                  selectedAnswer === null || isSubmitting
                    ? "opacity-50 cursor-not-allowed"
                    : ""
                }`}
              >
                {isSubmitting
                  ? "Submitting..."
                  : currentIndex + 1 < quizQuestions.length
                    ? "Next"
                    : "Finish quiz"}{" "}
                {!isSubmitting && <ArrowRight size={20} />}
              </button>
            </div>
          </div>
        ) : (
          <div className=" p-10 rounded-3xl flex flex-col items-center text-center animate-in zoom-in-95 duration-300">
            <Image
              alt="trophy"
              src="/images/icons/trophy.svg"
              width={64}
              height={64}
            />
            <h2 className="text-3xl font-extrabold text-white mb-2">
              {hasPassed
                ? "Quiz Completed Successfully!"
                : "Unfortunately, you did not pass the quiz."}
            </h2>
            <p className="text-white mb-8 text-lg">
              Your score is:{" "}
              <span
                className={`font-bold ${hasPassed ? "text-white" : "text-red-500"}`}
              >
                {scoreText}
              </span>
            </p>

            {hasPassed ? (
              <Link
                href={`/location/${id}/task`}
                className="inline-flex items-center gap-2 bg-white text-black px-8 py-4 rounded-xl font-bold text-lg active:translate-y-1 active:shadow-none transition-all"
              >
                Practical Task <ArrowRight size={24} />
              </Link>
            ) : (
              <button
                type="button"
                onClick={restartQuiz}
                className="inline-flex items-center gap-2 bg-red-500 hover:bg-red-400 text-white px-8 py-4 rounded-xl font-bold text-lg active:translate-y-1 active:shadow-none transition-all"
              >
                Try Again <ArrowRight size={24} />
              </button>
            )}
          </div>
        )}
      </Modal>
    </div>
  );
}
