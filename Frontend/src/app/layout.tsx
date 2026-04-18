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
        <GoogleOAuthProvider clientId='10566292422-hdcpl3bpqp35r73cv1d6bpb0avr2u2kr.apps.googleusercontent.com'>
          {children}
        </GoogleOAuthProvider>
      </body>
    </html>
  );
}
