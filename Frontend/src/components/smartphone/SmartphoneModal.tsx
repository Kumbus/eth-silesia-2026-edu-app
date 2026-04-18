'use client';

import { useEffect, useState, useRef } from 'react';
import { X } from 'lucide-react';
import { useSmartphoneStore } from '@/store/useSmartphoneStore';
import DesktopScreen from './DekstopScreen';
import WalletApp from './apps/CryptoWallet';

export default function SmartphoneModal() {
	const { isOpen, closePhone, currentApp, goHome } = useSmartphoneStore();

	// Local render state to control mount/unmount while animating
	const [render, setRender] = useState(isOpen);
	const ANIM_DURATION = 120; // ms — snappy feel

	const phoneRef = useRef<HTMLDivElement | null>(null);
	const backdropRef = useRef<HTMLDivElement | null>(null);
	const animatingRef = useRef(false);

	// Helper to wait for an Animation to finish with fallbacks
	const waitForAnimation = (anim?: Animation | null) => {
		if (!anim) return Promise.resolve();
		const anyAnim = anim as any;
		if (anyAnim.finished && typeof anyAnim.finished.then === 'function') {
			return anyAnim.finished as Promise<void>;
		}
		return new Promise<void>((resolve) => {
			let done = false;
			const finish = () => {
				if (done) return;
				done = true;
				resolve();
			};
			try {
				anyAnim.onfinish = finish;
				anyAnim.oncancel = finish;
				// safety timeout if browser doesn't support callbacks
				setTimeout(finish, ANIM_DURATION + 50);
			} catch (e) {
				setTimeout(finish, ANIM_DURATION + 50);
			}
		});
	};

	useEffect(() => {
		let mounted = true;
		let raf: number | null = null;

		if (isOpen) {
			// Mount first, then play the entry animation
			setRender(true);
			raf = requestAnimationFrame(() => {
				if (!mounted) return;
				try {
					backdropRef.current?.animate(
						[{ opacity: 0 }, { opacity: 1 }],
						{ duration: ANIM_DURATION, easing: 'cubic-bezier(.22,1,.36,1)', fill: 'forwards' }
					);
					phoneRef.current?.animate(
						[
							{ transform: 'translateY(100vh) scale(.98)', opacity: 0 },
							{ transform: 'translateY(0) scale(1)', opacity: 1 },
						],
						{ duration: ANIM_DURATION, easing: 'cubic-bezier(.22,1,.36,1)', fill: 'forwards' }
					);
				} catch (e) {
					// ignore
				}
			});

			return () => {
				mounted = false;
				if (raf) cancelAnimationFrame(raf);
			};
		} else {
			// External close — animate then unmount
			if (!render) return;
			if (animatingRef.current) return; // already animating
			animatingRef.current = true;
			(async () => {
				let phoneAnim: Animation | null = null;
				let backAnim: Animation | null = null;
				try {
					backAnim = backdropRef.current?.animate(
						[{ opacity: 1 }, { opacity: 0 }],
						{ duration: ANIM_DURATION, easing: 'cubic-bezier(.22,1,.36,1)', fill: 'forwards' }
					);
					phoneAnim = phoneRef.current?.animate(
						[
							{ transform: 'translateY(0) scale(1)', opacity: 1 },
							{ transform: 'translateY(100vh) scale(.98)', opacity: 0 },
						],
						{ duration: ANIM_DURATION, easing: 'cubic-bezier(.22,1,.36,1)', fill: 'forwards' }
					);
				} catch (e) {
					// ignore
				}
				try {
					await Promise.all([waitForAnimation(phoneAnim), waitForAnimation(backAnim)]);
				} catch (e) {
					// ignore
				}
				if (!mounted) return;
				animatingRef.current = false;
				setRender(false);
			})();
		}
	}, [isOpen]);

	// handleClose: animate then close store
	const handleClose = () => {
		if (animatingRef.current) return;
		animatingRef.current = true;
		let phoneAnim: Animation | null = null;
		let backAnim: Animation | null = null;
		try {
			backAnim = backdropRef.current?.animate(
				[{ opacity: 1 }, { opacity: 0 }],
				{ duration: ANIM_DURATION, easing: 'cubic-bezier(.22,1,.36,1)', fill: 'forwards' }
			);
			phoneAnim = phoneRef.current?.animate(
				[
					{ transform: 'translateY(0) scale(1)', opacity: 1 },
					{ transform: 'translateY(100vh) scale(.98)', opacity: 0 },
				],
				{ duration: ANIM_DURATION, easing: 'cubic-bezier(.22,1,.36,1)', fill: 'forwards' }
			);
		} catch (e) {
			// ignore
		}
		Promise.all([waitForAnimation(phoneAnim), waitForAnimation(backAnim)]).then(() => {
			closePhone();
			setRender(false);
			animatingRef.current = false;
		}).catch(() => {
			closePhone();
			setRender(false);
			animatingRef.current = false;
		});
	};

	if (!render) return null;

	return (
		<div className='fixed inset-0 z-[100] flex items-end justify-center p-6'>
			{/* Backdrop */}
			<div
				ref={backdropRef}
				className='absolute inset-0 bg-slate-900/80 backdrop-blur-md'
				onClick={handleClose}
			/>

			{/* Phone container (stopniowe wysuwanie z dolu) */}
			<div ref={phoneRef} className='relative' onClick={(e) => e.stopPropagation()}>
				{/* Przycisk zamknięcia urządzenia (Zewnętrzny) */}
				<button
					onClick={handleClose}
					className='absolute -top-12 right-0 text-white hover:text-red-400 font-bold flex items-center gap-2 transition-colors'>
					<X size={20} /> Odłóż telefon
				</button>

				{/* OBUDOWA TELEFONU */}
				<div className='w-[340px] h-[700px] bg-black rounded-[3.5rem] border-[12px] border-black shadow-2xl relative overflow-hidden flex flex-col ring-1 ring-slate-800'>
					{/* Dynamic Island / Notch (Zawsze na wierzchu) */}
					<div className='absolute top-2 inset-x-0 h-6 bg-black rounded-full w-28 mx-auto z-50 flex items-center justify-end px-2'>
						<div className='w-2 h-2 rounded-full bg-slate-800'></div>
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
