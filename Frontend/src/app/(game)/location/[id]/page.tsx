import Link from 'next/link';
import { Play, BookOpen, BrainCircuit, Smartphone, MapPin } from 'lucide-react';
import { cookies } from 'next/headers';
import { PlayButton } from '@/components/ui/ActionButtons';
import Modal from '@/components/ui/Modal';

interface LocationPageProps {
  params: Promise<{ id: string }>;
}

export default async function LocationStartPage({ params }: LocationPageProps) {
	const { id } = await params;
	const cookieStore = await cookies();
	const token = cookieStore.get('access_token')?.value;

	let location = {
		title: 'Nieznana lokacja',
		description: 'Przygotuj się na nowe wyzwanie! Rozpocznij tutorial by dowiedzieć się więcej.',
		themeColor: 'slate',
	};

	try {
		const res = await fetch(`http://backend:8000/api/scenarios/${id}`, {
			headers: token ? { Authorization: `Bearer ${token}` } : {},
			cache: 'no-store', // ensures data is fresh
		});
		if (res.ok) {
			const data = await res.json();
			location = {
				title: data.title || 'Nieznana lokacja',
				description: data.description || location.description,
				themeColor: 'sky',
			};
		}
	} catch (e) {
		console.error('Fetch error:', e);
	}

	return (
		<div className='flex-1 flex items-center justify-center p-6 bg-linear-to-b from-slate-200 to-slate-50'>
			<div className='max-w-2xl w-full bg-white rounded-3xl shadow-xl border-4 border-slate-200 p-8 sm:p-12 text-center relative overflow-hidden'>
				<div className='w-24 h-24 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-6 shadow-inner border-4 border-white'>
					<MapPin size={40} className='text-blue-500' />
				</div>

      <Modal className='max-w-2xl w-full rounded-3xl p-8 sm:p-12 text-center relative z-20 overflow-hidden shadow-xl'>
        <div className='flex justify-center mb-6'>
          <img src='/images/icons/hat.svg' alt='book' className='w-24 h-24' />
        </div>

        <h1 className='text-3xl sm:text-4xl font-extrabold text-white mb-4 tracking-tight'>
          {location.title}
        </h1>
        <p className='text-lg text-white font-[600] mb-10 leading-relaxed'>
          {location.description}
        </p>

        <div className='flex flex-col sm:flex-row justify-center items-center gap-4 sm:gap-6 mb-12'>
          <PlayButton href={`/location/${id}/tutorial`}>Rozpocznij</PlayButton>
        </div>
      </Modal>
    </div></div>);
}
