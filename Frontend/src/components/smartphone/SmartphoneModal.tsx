'use client';

import { useState } from 'react';
import { X } from 'lucide-react';
import { useSmartphoneStore } from '@/store/useSmartphoneStore';
import { useDialogStore } from '@/store/useDialogStore';
import DesktopScreen from './DekstopScreen';
import WalletApp from './apps/CryptoWallet';
import MobileDEX from './apps/DEX';
import FullscreenDEX from '@/components/dex/FullscreenDEX';

export default function SmartphoneModal() {
	const { isOpen, closePhone, currentApp, goHome, setDexUnlocked, dexUnlocked, openApp } = useSmartphoneStore();
	const { showDialog } = useDialogStore();
	const [dexFullscreen, setDexFullscreen] = useState(false);

	if (!isOpen && !dexFullscreen) return null;

	const handleDexTaskComplete = () => {
		const store = useSmartphoneStore.getState();
		
		// Jeśli już zaliczone lub brak aktywnego scenariusza (dla pewności), nie rób nic
		if (store.taskCompleted) return;

		// Zalicz task, odblokuj fullscreen
		store.completeTask();
		setDexUnlocked(true);
		
		const isAlreadyInFullscreen = dexFullscreen;

		setTimeout(() => {
			showDialog(
				isAlreadyInFullscreen ? [
					'🎉 Niesamowite! Właśnie wykonałeś swój pierwszy swap na profesjonalnym terminalu!',
					'Twoje zadanie w module 3 zostało zaliczone.',
					'Możesz teraz swobodnie handlować, śledzić wykresy i budować swój kapitał.',
					'Wróć na mapę, aby odebrać nagrody i przejść do kolejnych wyzwań.'
				] : [
					'🎉 Gratulacje! Dokonałeś swojego pierwszego swapu!',
					'Właśnie odblokowałeś pełnowymiarową giełdę EthDEX.',
					'Możesz teraz korzystać z profesjonalnego interfejsu — wykresów, aktualności i płynnego handlu.',
					'Aby wejść na giełdę, kliknij przycisk "Giełda" w prawym górnym rogu aplikacji DEX.'
				],
				'ETH Syrenka'
			);
		}, 500);
	};

	return (
		<>
			{/* Fullscreen DEX (renders outside phone modal) */}
			{dexFullscreen && (
				<FullscreenDEX 
					onClose={() => {
						setDexFullscreen(false);
						openApp('DEX');
					}} 
					onSwapSuccess={handleDexTaskComplete}
				/>
			)}

			{isOpen && (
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
							{/* Dynamic Island / Notch */}
							<div className='absolute top-2 inset-x-0 h-6 bg-black rounded-full w-28 mx-auto z-50 flex items-center justify-end px-2'>
								<div className='w-2 h-2 rounded-full bg-slate-800'></div>
							</div>

							{/* EKRAN TELEFONU */}
							<div className='flex-1 w-full h-full relative bg-black flex flex-col overflow-hidden rounded-[2.5rem]'>
								{currentApp === null && <DesktopScreen />}
								{currentApp === 'CryptoWallet' && <WalletApp />}
								{currentApp === 'DEX' && (
									<MobileDEX
										onOpenFullscreen={() => {
											if (dexUnlocked) {
												closePhone();
												setDexFullscreen(true);
											}
										}}
										onTaskComplete={handleDexTaskComplete}
									/>
								)}

								{/* Pasek Home */}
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
			)}
		</>
	);
}

