import type { Metadata } from 'next';
import { Geist, Geist_Mono } from 'next/font/google';
import './globals.css';
import GlobalGameUI from '@/components/ui/GlobalGameUI';
import GlobalMapBackground from '@/components/shared/GlobalMapBackground';
import { GoogleOAuthProvider } from '@react-oauth/google';

const geistSans = Geist({
	variable: '--font-geist-sans',
	subsets: ['latin'],
});

const geistMono = Geist_Mono({
	variable: '--font-geist-mono',
	subsets: ['latin'],
});

export const metadata: Metadata = {
	title: 'Hackathon 2026',
	description: 'Hackathon 2026',
};

export default function RootLayout({
	children,
}: Readonly<{
	children: React.ReactNode;
}>) {
	return (
		<html
			lang='en'
			className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}>
			<body className='min-h-full flex flex-col'>
				<GlobalMapBackground />
				
				<GlobalGameUI />
				<GoogleOAuthProvider clientId='998833154558-q7vgob2ci6b4u3cbtu1p67r8qu6l5shm.apps.googleusercontent.com'>
					{children}
				</GoogleOAuthProvider>
			</body>
		</html>
	);
}
