'use client';

import { X } from 'lucide-react';
import { useSmartphoneStore } from '@/store/useSmartphoneStore';
import DesktopScreen from './DekstopScreen';
import WalletApp from './apps/CryptoWallet';

export default function SmartphoneModal() {
	const { isOpen, closePhone, currentApp, goHome } = useSmartphoneStore();

	if (!isOpen) return null;

	return (
		<div className='fixed inset-0 bg-slate-900/80 backdrop-blur-md z-[100] flex items-center justify-center p-4 animate-in fade-in duration-200'>
			<div className='relative animate-in zoom-in-95 duration-300'>
				{/* Przycisk zamknięcia urządzenia (Zewnętrzny) */}
				<button
					onClick={closePhone}
					className='absolute -top-12 right-0 text-white hover:text-red-400 font-bold flex items-center gap-2 transition-colors'>
					<X size={20} /> Odłóż telefon
				</button>

				{/* OBUDOWA TELEFONU */}
				<div className='w-[340px] h-[700px] bg-black rounded-[3.5rem] border-[12px] border-black shadow-2xl relative overflow-hidden flex flex-col ring-1 ring-slate-800'>
					{/* Dynamic Island / Notch (Zawsze na wierzchu) */}
					<div className='absolute top-2 inset-x-0 h-6 bg-black rounded-full w-28 mx-auto z-50 flex items-center justify-end px-2'>
						<div className='w-2 h-2 rounded-full bg-slate-800'></div>{' '}
						{/* Obiektyw kamery */}
					</div>

					{/* EKRAN TELEFONU (Renderowanie warunkowe na bazie currentApp) */}
					<div className='flex-1 w-full h-full relative bg-black flex flex-col overflow-hidden rounded-[2.5rem]'>
						{/* 1. Ekran Główny */}
						{currentApp === null && <DesktopScreen />}

						{/* 2. Aplikacje */}
						{currentApp === 'CryptoWallet' && <WalletApp />}

						{/* Pasek "Home" (jak w iOS - wyjście z aplikacji na pulpit) */}
						{currentApp !== null && (
							<div
								className='absolute bottom-1 left-0 right-0 h-8 flex justify-center items-end pb-2 cursor-pointer z-50'
								onClick={goHome}
								title='Wróć do ekranu głównego'>
								<div className='w-1/3 h-1.5 bg-black/50 hover:bg-black rounded-full transition-colors'></div>
							</div>
						)}
					</div>
				</div>
			</div>
		</div>
	);
}
