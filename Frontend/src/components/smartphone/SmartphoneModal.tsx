'use client';

import { useState, useEffect } from 'react';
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

	// Local mount/visibility states for animation
	const [mounted, setMounted] = useState(false);
	const [visible, setVisible] = useState(false);

	const [dexMounted, setDexMounted] = useState(false);
	const [dexVisible, setDexVisible] = useState(false);


	const handleDexTaskComplete = () => {
		const store = useSmartphoneStore.getState();
		
		// If already completed or there is no active scenario, do nothing
		if (store.taskCompleted) return;

		// Complete the task and unlock fullscreen
		store.completeTask();
		setDexUnlocked(true);
		
		const isAlreadyInFullscreen = dexFullscreen;

		setTimeout(() => {
			showDialog(
				isAlreadyInFullscreen ? [
					'🎉 Amazing! You just performed your first swap on the professional terminal!',
					'Your Module 3 task has been completed.',
					'You can now freely trade, view charts and grow your portfolio.',
					'Return to the map to collect rewards and continue to the next challenges.'
				] : [
					'🎉 Congratulations! You completed your first swap!',
					'You have unlocked the full-size EthDEX exchange.',
					'You can now use the professional interface — charts, news and smooth trading.',
					'To open the exchange, click the "Exchange" button in the top-right corner of the DEX app.'
				],
				'ETH Mermaid'
			);
		}, 500);
	};

	// Manage phone modal mount/visibility
	useEffect(() => {
		if (isOpen) {
			setMounted(true);
			setTimeout(() => setVisible(true), 10);
		} else {
			setVisible(false);
			setTimeout(() => setMounted(false), 300);
		}
	}, [isOpen]);

	// Manage fullscreen dex mount/visibility
	useEffect(() => {
		if (dexFullscreen) {
			setDexMounted(true);
			setTimeout(() => setDexVisible(true), 10);
		} else {
			setDexVisible(false);
			setTimeout(() => setDexMounted(false), 300);
		}
	}, [dexFullscreen]);

	const handleOpenFullscreen = () => {
		if (!dexUnlocked) return;
		closePhone();
		setDexFullscreen(true);
	};

	const handleCloseFullscreen = () => {
		setDexVisible(false);
		setTimeout(() => {
			setDexMounted(false);
			setDexFullscreen(false);
			openApp('DEX');
		}, 300);
	};

	// Prevent rendering if nothing is mounted (hooks above must run before this check)
	if (!mounted && !dexMounted) return null;

	return (
		<>
			{/* Fullscreen DEX (renders outside phone modal) */}
			{dexMounted && (
				<div className={`fixed inset-0 z-[200] flex items-end justify-center ${dexVisible ? 'opacity-100' : 'opacity-0 pointer-events-none'}`}>
					{/* Backdrop - click to close */}
					<div className='absolute inset-0 bg-slate-900/80 backdrop-blur-md' onClick={handleCloseFullscreen} />
					{/* Container for slide-up panel */}
					<div className={`relative w-full max-w-[calc(100vw-60px)] mb-4 transition-transform duration-300 ${dexVisible ? 'translate-y-0' : 'translate-y-full'}`}>
						{/* Close button at top-right */}
						<button onClick={handleCloseFullscreen} className='absolute -top-10 right-0 text-white hover:text-red-400 font-bold flex items-center gap-2 z-50'>
							<X size={20} /> Close
						</button>
						<FullscreenDEX 
							onClose={handleCloseFullscreen}
							onSwapSuccess={handleDexTaskComplete}
						/>
					</div>
				</div>
			)}

			{mounted && (
				<div className={`fixed inset-0 bg-slate-900/80 backdrop-blur-md z-[100] flex items-center justify-center p-4 transition-opacity duration-300 ${visible ? 'opacity-100' : 'opacity-0 pointer-events-none'}`}>
					<div className={`relative transition-transform duration-300 ${visible ? 'translate-y-0' : 'translate-y-full'}`}>

						{/* External device close button */}
						<button
							onClick={closePhone}
							className='absolute -top-12 right-0 text-white hover:text-red-400 font-bold flex items-center gap-2 transition-colors'>
							<X size={20} /> Close phone
						</button>

						{/* PHONE BODY */}
						<div className='w-[340px] h-[700px] bg-black rounded-[3.5rem] border-[12px] border-black shadow-2xl relative overflow-hidden flex flex-col ring-1 ring-slate-800'>
							{/* Dynamic Island / Notch */}
							<div className='absolute top-2 inset-x-0 h-6 bg-black rounded-full w-28 mx-auto z-50 flex items-center justify-end px-2'>
								<div className='w-2 h-2 rounded-full bg-slate-800'></div>
							</div>

							{/* PHONE SCREEN */}
							<div className='flex-1 w-full h-full relative bg-black flex flex-col overflow-hidden rounded-[2.5rem]'>
								{currentApp === null && <DesktopScreen />}
								{currentApp === 'CryptoWallet' && <WalletApp />}
								{currentApp === 'DEX' && (
									<MobileDEX
										onOpenFullscreen={handleOpenFullscreen}
										onTaskComplete={handleDexTaskComplete}
									/>
								)}

								{/* Home Bar */}
								{currentApp !== null && (
									<div
										className='absolute bottom-1 left-0 right-0 h-8 flex justify-center items-end pb-2 cursor-pointer z-50'
										onClick={goHome}
										title='Return to home screen'>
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
