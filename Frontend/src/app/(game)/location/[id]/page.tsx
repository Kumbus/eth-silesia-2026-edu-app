import Link from 'next/link';
import { Play, BookOpen, BrainCircuit, Smartphone, MapPin } from 'lucide-react';

const locationData = {
	intro: {
		title: 'Intro',
		description:
			'Witaj w pierwszej lokacji! Zanim zaczniesz korzystać z kryptowalut, musisz zrozumieć, czym jest blockchain i dlaczego jest bezpieczny.',
		themeColor: 'sky',
	},
	transfers: {
		title: 'Transfer i kryptoportfel',
		description:
			'Przejdź przez gęsty las pełen szyfrów. Tutaj nauczysz się zabezpieczać swoje dane.',
		themeColor: 'emerald',
	},
	defi: {
		title: 'DeFi',
		description:
			'Dotarłeś do tajemniczej jaskini DeFi! Tutaj poznasz tajniki zdecentralizowanych finansów i jak z nich korzystać.',
		themeColor: 'purple',
	},
};

interface LocationPageProps {
	params: Promise<{ id: string }>;
}

export default async function LocationStartPage({ params }: LocationPageProps) {
	const { id } = await params;

	const location = locationData[id as keyof typeof locationData] || {
		title: 'Nieznana lokacja',
		description: 'Brak danych dla tego modułu na mapie.',
		themeColor: 'slate',
	};

	return (
		<div className='flex-1 flex items-center justify-center p-6 bg-linear-to-b from-slate-200 to-slate-50'>
			<div className='max-w-2xl w-full bg-white rounded-3xl shadow-xl border-4 border-slate-200 p-8 sm:p-12 text-center relative overflow-hidden'>
				<div className='w-24 h-24 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-6 shadow-inner border-4 border-white'>
					<MapPin size={40} className='text-blue-500' />
				</div>

				<h1 className='text-3xl sm:text-4xl font-extrabold text-slate-800 mb-4 tracking-tight'>
					{location.title}
				</h1>
				<p className='text-lg text-slate-600 mb-10 leading-relaxed'>
					{location.description}
				</p>

				<div className='flex flex-col sm:flex-row justify-center items-center gap-4 sm:gap-6 mb-12'>
					<div className='flex items-center gap-2 text-slate-700 font-bold bg-slate-50 px-4 py-2 rounded-lg border-2 border-slate-100'>
						<BookOpen size={20} className='text-blue-500' />
						<span>1. Tutorial</span>
					</div>

					<div className='w-1 h-6 sm:w-6 sm:h-1 bg-slate-200 rounded'></div>

					<div className='flex items-center gap-2 text-slate-700 font-bold bg-slate-50 px-4 py-2 rounded-lg border-2 border-slate-100'>
						<BrainCircuit size={20} className='text-purple-500' />
						<span>2. Quiz</span>
					</div>

					<div className='w-1 h-6 sm:w-6 sm:h-1 bg-slate-200 rounded'></div>

					<div className='flex items-center gap-2 text-slate-700 font-bold bg-slate-50 px-4 py-2 rounded-lg border-2 border-slate-100'>
						<Smartphone size={20} className='text-emerald-500' />
						<span>3. Zadanie</span>
					</div>
				</div>

				<Link
					href={`/location/${id}/tutorial`}
					className='inline-flex items-center justify-center gap-3 px-10 py-5 text-xl font-bold text-white bg-blue-500 rounded-2xl hover:bg-blue-400 active:translate-y-2 active:shadow-[0_0px_0_rgb(29,78,216)] shadow-[0_8px_0_rgb(37,99,235)] transition-all cursor-pointer'>
					<Play size={28} fill='currentColor' />
					Rozpocznij
				</Link>
			</div>
		</div>
	);
}
