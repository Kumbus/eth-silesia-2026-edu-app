import { BrainCircuit, Smartphone } from 'lucide-react';
import { PlayButton } from '@/components/ui/ActionButtons';
import Modal from '@/components/ui/Modal';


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
    <div className='relative flex-1 flex items-center justify-center p-6 bg-transparent'>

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
    </div>);
}
