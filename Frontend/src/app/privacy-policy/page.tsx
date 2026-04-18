'use client';

import { useRouter } from 'next/navigation';
import { ChevronLeft, ShieldCheck } from 'lucide-react';

export default function PrivacyPolicyPage() {
	const router = useRouter();

	return (
		<div className='relative min-h-screen w-full flex flex-col items-center bg-slate-50 py-12 px-4 overflow-y-auto'>
			{/* BACKGROUND BLUR */}
			<div
				className='fixed inset-0 bg-cover bg-center scale-110 blur-3xl opacity-20 pointer-events-none'
				style={{ backgroundImage: "url('/images/map.jpg')" }}
			/>

			{/* HEADER / NAVIGATION */}
			<div className='relative z-10 w-full max-w-3xl mb-8 flex items-center justify-between'>
				<button
					onClick={() => router.back()}
					className='flex items-center gap-2 text-slate-500 hover:text-blue-600 font-bold transition-colors group'>
					<ChevronLeft size={20} className='group-hover:-translate-x-1 transition-transform' />
					Wróć do logowania
				</button>
				<div className='flex items-center gap-2 bg-blue-100 text-blue-700 px-4 py-1.5 rounded-full text-xs font-black uppercase tracking-widest'>
					<ShieldCheck size={16} />
					Bezpieczeństwo i Prywatność
				</div>
			</div>

			{/* CONTENT CARD */}
			<main className='relative z-10 w-full max-w-3xl bg-white rounded-[2rem] shadow-xl border border-slate-100 p-8 md:p-12'>
				<article className='prose prose-slate max-w-none'>
					<h1 className='text-3xl font-black text-slate-900 mb-2 tracking-tight'>
						Regulamin i Polityka Prywatności
					</h1>
					<p className='text-sm text-slate-500 font-bold uppercase tracking-widest mb-8'>
						Gra Edukacyjna [nazwa gry]
					</p>

					<div className='bg-slate-50 rounded-2xl p-6 border border-slate-100 mb-8'>
						<p className='text-xs font-bold text-slate-400 uppercase tracking-wider mb-4'>Informacje o Administratorze</p>
						<ul className='space-y-2 text-sm text-slate-700'>
							<li><span className='font-bold text-slate-900'>Podmiot:</span>XXX</li>
							<li><span className='font-bold text-slate-900'>Adres:</span>XXX</li>
							<li><span className='font-bold text-slate-900'>Kontakt:</span>xxx@xxx.com</li>
						</ul>
					</div>

					<section className='space-y-6'>
						<div>
							<h3 className='text-lg font-bold text-slate-900 flex items-center gap-2'>
								<span className='w-6 h-6 rounded-lg bg-slate-900 text-white flex items-center justify-center text-[10px]'>01</span>
								Postanowienia ogólne
							</h3>
							<div className='pl-8 mt-2 space-y-2 text-sm text-slate-600 leading-relaxed'>
								<p>1. Niniejszy dokument określa zasady korzystania z gry edukacyjnej o tematyce blockchain (dalej: "Gra") oraz zasady ochrony danych osobowych użytkowników (RODO).</p>
								<p>2. Korzystanie z Gry jest dobrowolne i oznacza akceptację niniejszego regulaminu.</p>
								<p>3. Gra służy celom edukacyjnym i nie stanowi porady inwestycyjnej ani finansowej.</p>
							</div>
						</div>

						<div>
							<h3 className='text-lg font-bold text-slate-900 flex items-center gap-2'>
								<span className='w-6 h-6 rounded-lg bg-slate-900 text-white flex items-center justify-center text-[10px]'>02</span>
								Rejestracja i logowanie (Google OAuth)
							</h3>
							<div className='pl-8 mt-2 space-y-2 text-sm text-slate-600 leading-relaxed'>
								<p>1. Dostęp do pełnych funkcjonalności Gry (zapisywanie postępów, rankingi) wymaga zalogowania się za pomocą konta Google (usługa OAuth 2.0).</p>
								<p>2. Administrator nie przechowuje haseł użytkowników. Proces uwierzytelniania odbywa się po stronie Google LLC.</p>
								<p>3. Podczas logowania Gra pobiera z profilu Google następujące dane:</p>
								<ul className='list-disc pl-5 mt-2 space-y-1'>
									<li><span className='font-bold text-slate-800'>Imię i nazwisko</span> – do personalizacji konta i wyświetlania w grze.</li>
									<li><span className='font-bold text-slate-800'>Adres e-mail</span> – służący jako unikalny identyfikator użytkownika.</li>
									<li><span className='font-bold text-slate-800'>Awatar (zdjęcie profilowe)</span> – do wyświetlania w interfejsie użytkownika.</li>
								</ul>
							</div>
						</div>

						<div className='bg-blue-50/50 rounded-2xl p-6 border border-blue-100'>
							<h3 className='text-lg font-bold text-blue-900 flex items-center gap-2'>
								<span className='w-6 h-6 rounded-lg bg-blue-900 text-white flex items-center justify-center text-[10px]'>03</span>
								Klauzula informacyjna RODO
							</h3>
							<div className='pl-8 mt-4 space-y-4 text-sm text-blue-800 leading-relaxed'>
								<p><span className='font-bold'>Administrator Danych:</span> Administratorem Twoich danych jest XXX z siedzibą w XXX.</p>
								<p><span className='font-bold'>Cel przetwarzania:</span> Dane przetwarzane są w celu świadczenia usługi drogą elektroniczną (umożliwienie rozgrywki, zapisywanie wyników edukacyjnych) na podstawie art. 6 ust. 1 lit. b RODO (wykonanie umowy).</p>
								<p><span className='font-bold'>Odbiorcy danych:</span> Dane mogą być przekazywane podmiotom wspierającym obsługę techniczną (hosting) oraz Google LLC w celu uwierzytelnienia.</p>
								<p><span className='font-bold'>Przekazywanie danych poza EOG:</span> W związku z korzystaniem z usług Google, dane mogą być przesyłane do serwerów w USA. Google zapewnia odpowiedni stopień ochrony poprzez stosowanie standardowych klauzul umownych lub certyfikację w ramach Data Privacy Framework.</p>
								<p><span className='font-bold'>Okres przechowywania:</span> Dane są przechowywane do czasu usunięcia konta przez użytkownika lub zakończenia świadczenia usługi przez Administratora.</p>
								<p><span className='font-bold'>Twoje prawa:</span> Masz prawo do dostępu do swoich danych, ich sprostowania, usunięcia ("prawo do bycia zapomnianym"), ograniczenia przetwarzania oraz wniesienia skargi do Prezesa Urzędu Ochrony Danych Osobowych.</p>
							</div>
						</div>

						<div>
							<h3 className='text-lg font-bold text-slate-900 flex items-center gap-2'>
								<span className='w-6 h-6 rounded-lg bg-slate-900 text-white flex items-center justify-center text-[10px]'>04</span>
								Zasady korzystania z Gry
							</h3>
							<div className='pl-8 mt-2 space-y-2 text-sm text-slate-600 leading-relaxed'>
								<p>1. Użytkownik zobowiązuje się do korzystania z Gry zgodnie z jej przeznaczeniem.</p>
								<p>2. Zabrania się podejmowania działań mogących zakłócić pracę serwerów lub manipulowania wynikami gry (hacking, boty).</p>
								<p>3. Administrator zastrzega sobie prawo do czasowego zawieszenia dostępności Gry w celach konserwacyjnych.</p>
							</div>
						</div>

						<div>
							<h3 className='text-lg font-bold text-slate-900 flex items-center gap-2'>
								<span className='w-6 h-6 rounded-lg bg-slate-900 text-white flex items-center justify-center text-[10px]'>05</span>
								Bezpieczeństwo i pliki cookies
							</h3>
							<div className='pl-8 mt-2 space-y-2 text-sm text-slate-600 leading-relaxed'>
								<p>1. Gra wykorzystuje niezbędne tokeny sesyjne (pliki cookies o charakterze technicznym) w celu utrzymania zalogowanego stanu użytkownika.</p>
								<p>2. Administrator dokłada wszelkich starań, aby dane użytkowników były zabezpieczone przed nieuprawnionym dostępem.</p>
							</div>
						</div>

						<div className='pt-8 border-t border-slate-100'>
							<h3 className='text-lg font-bold text-slate-900 flex items-center gap-2'>
								<span className='w-6 h-6 rounded-lg bg-slate-900 text-white flex items-center justify-center text-[10px]'>06</span>
								Kontakt i usunięcie konta
							</h3>
							<div className='pl-8 mt-2 space-y-2 text-sm text-slate-600 leading-relaxed'>
								<p>Użytkownik może w każdej chwili zażądać usunięcia swoich danych i konta, wysyłając wiadomość e-mail na adres: <span className='font-bold text-blue-600'>xxx@xxx.com</span>.</p>
								<p>Wszelkie uwagi dotyczące działania Gry prosimy zgłaszać na powyższy adres.</p>
							</div>
						</div>
					</section>
				</article>

				<button
					onClick={() => router.back()}
					className='mt-12 w-full bg-slate-900 text-white py-4 rounded-2xl font-bold hover:bg-slate-800 transition-all active:scale-[0.98] shadow-lg shadow-slate-200'>
					Przeczytałem i wracam do logowania
				</button>
			</main>
			
			<footer className='relative z-10 mt-8 text-center text-[10px] text-slate-400 font-bold uppercase tracking-[0.2em]'>
				&copy; 2026 [nazwa gry]
			</footer>
		</div>
	);
}
