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
					Back to login
				</button>
				<div className='flex items-center gap-2 bg-blue-100 text-blue-700 px-4 py-1.5 rounded-full text-xs font-black uppercase tracking-widest'>
					<ShieldCheck size={16} />
					Security and Privacy
				</div>
			</div>

			{/* CONTENT CARD */}
			<main className='relative z-10 w-full max-w-3xl bg-white rounded-[2rem] shadow-xl border border-slate-100 p-8 md:p-12'>
				<article className='prose prose-slate max-w-none'>
					<h1 className='text-3xl font-black text-slate-900 mb-2 tracking-tight'>
						Terms and Privacy Policy
					</h1>
					<p className='text-sm text-slate-500 font-bold uppercase tracking-widest mb-8'>
						Educational Game [game name]
					</p>

					<div className='bg-slate-50 rounded-2xl p-6 border border-slate-100 mb-8'>
						<p className='text-xs font-bold text-slate-400 uppercase tracking-wider mb-4'>Administrator Information</p>
						<ul className='space-y-2 text-sm text-slate-700'>
							<li><span className='font-bold text-slate-900'>Entity:</span> XXX</li>
							<li><span className='font-bold text-slate-900'>Address:</span> XXX</li>
							<li><span className='font-bold text-slate-900'>Contact:</span> xxx@xxx.com</li>
						</ul>
					</div>

					<section className='space-y-6'>
						<div>
							<h3 className='text-lg font-bold text-slate-900 flex items-center gap-2'>
								<span className='w-6 h-6 rounded-lg bg-slate-900 text-white flex items-center justify-center text-[10px]'>01</span>
								General Provisions
							</h3>
							<div className='pl-8 mt-2 space-y-2 text-sm text-slate-600 leading-relaxed'>
								<p>1. This document defines the rules for using the blockchain-themed educational game (the "Game") and the rules for protecting users' personal data (GDPR).</p>
								<p>2. Use of the Game is voluntary and means acceptance of these terms.</p>
								<p>3. The Game is for educational purposes only and does not constitute investment or financial advice.</p>
							</div>
						</div>

						<div>
							<h3 className='text-lg font-bold text-slate-900 flex items-center gap-2'>
								<span className='w-6 h-6 rounded-lg bg-slate-900 text-white flex items-center justify-center text-[10px]'>02</span>
								Registration and Login (Google OAuth)
							</h3>
							<div className='pl-8 mt-2 space-y-2 text-sm text-slate-600 leading-relaxed'>
								<p>1. Access to the full Game functionality (progress saving, leaderboards) requires logging in with a Google account (OAuth 2.0 service).</p>
								<p>2. The Administrator does not store user passwords. Authentication is handled by Google LLC.</p>
								<p>3. During login, the Game retrieves the following data from the Google profile:</p>
								<ul className='list-disc pl-5 mt-2 space-y-1'>
									<li><span className='font-bold text-slate-800'>Full name</span> - for account personalization and display in the game.</li>
									<li><span className='font-bold text-slate-800'>Email address</span> - used as a unique user identifier.</li>
									<li><span className='font-bold text-slate-800'>Avatar (profile picture)</span> - for display in the user interface.</li>
								</ul>
							</div>
						</div>

						<div className='bg-blue-50/50 rounded-2xl p-6 border border-blue-100'>
							<h3 className='text-lg font-bold text-blue-900 flex items-center gap-2'>
								<span className='w-6 h-6 rounded-lg bg-blue-900 text-white flex items-center justify-center text-[10px]'>03</span>
								GDPR Information Clause
							</h3>
							<div className='pl-8 mt-4 space-y-4 text-sm text-blue-800 leading-relaxed'>
								<p><span className='font-bold'>Data Controller:</span> The controller of your data is XXX with its registered office at XXX.</p>
								<p><span className='font-bold'>Purpose of processing:</span> Data is processed to provide the electronic service (enabling gameplay and saving educational results) pursuant to Article 6(1)(b) GDPR (performance of a contract).</p>
								<p><span className='font-bold'>Data recipients:</span> Data may be shared with entities supporting technical operations (hosting) and with Google LLC for authentication.</p>
								<p><span className='font-bold'>Data transfer outside the EEA:</span> Because Google services are used, data may be transferred to servers in the United States. Google provides an appropriate level of protection through standard contractual clauses or certification under the Data Privacy Framework.</p>
								<p><span className='font-bold'>Storage period:</span> Data is stored until the user deletes the account or the Administrator ends the provision of the service.</p>
								<p><span className='font-bold'>Your rights:</span> You have the right to access, correct, delete ("right to be forgotten"), restrict processing of your data, and file a complaint with the competent data protection authority.</p>
							</div>
						</div>

						<div>
							<h3 className='text-lg font-bold text-slate-900 flex items-center gap-2'>
								<span className='w-6 h-6 rounded-lg bg-slate-900 text-white flex items-center justify-center text-[10px]'>04</span>
								Game Rules
							</h3>
							<div className='pl-8 mt-2 space-y-2 text-sm text-slate-600 leading-relaxed'>
								<p>1. The user agrees to use the Game in accordance with its intended purpose.</p>
								<p>2. Actions that may disrupt server operations or manipulate game results (hacking, bots) are prohibited.</p>
								<p>3. The Administrator reserves the right to temporarily suspend Game availability for maintenance.</p>
							</div>
						</div>

						<div>
							<h3 className='text-lg font-bold text-slate-900 flex items-center gap-2'>
								<span className='w-6 h-6 rounded-lg bg-slate-900 text-white flex items-center justify-center text-[10px]'>05</span>
								Security and Cookies
							</h3>
							<div className='pl-8 mt-2 space-y-2 text-sm text-slate-600 leading-relaxed'>
								<p>1. The Game uses necessary session tokens (technical cookies) to keep users logged in.</p>
								<p>2. The Administrator makes every effort to protect user data against unauthorized access.</p>
							</div>
						</div>

						<div className='pt-8 border-t border-slate-100'>
							<h3 className='text-lg font-bold text-slate-900 flex items-center gap-2'>
								<span className='w-6 h-6 rounded-lg bg-slate-900 text-white flex items-center justify-center text-[10px]'>06</span>
								Contact and Account Deletion
							</h3>
							<div className='pl-8 mt-2 space-y-2 text-sm text-slate-600 leading-relaxed'>
								<p>The user may request deletion of their data and account at any time by sending an email to: <span className='font-bold text-blue-600'>xxx@xxx.com</span>.</p>
								<p>Please send any comments about the Game to the address above.</p>
							</div>
						</div>
					</section>
				</article>

				<button
					onClick={() => router.back()}
					className='mt-12 w-full bg-slate-900 text-white py-4 rounded-2xl font-bold hover:bg-slate-800 transition-all active:scale-[0.98] shadow-lg shadow-slate-200'>
					I have read this and am returning to login
				</button>
			</main>
			
			<footer className='relative z-10 mt-8 text-center text-[10px] text-slate-400 font-bold uppercase tracking-[0.2em]'>
				&copy; 2026 [game name]
			</footer>
		</div>
	);
}
