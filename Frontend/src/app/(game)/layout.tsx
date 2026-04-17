import Link from 'next/link';
import { Map } from 'lucide-react';
import { ReactNode } from 'react';
import CharacterDialog from '@/components/character/CharacterDialog';
import GlobalGameUI from '@/components/ui/GlobalGameUI';

interface LocationLayoutProps {
	children: ReactNode;
	params: Promise<{ id: string }>;
}

export default async function LocationLayout({
	children,
	params,
}: LocationLayoutProps) {
	const { id } = await params;

	return (
		<div className='min-h-screen bg-slate-50 flex flex-col font-sans'>
			<main className='flex-1 flex flex-col relative overflow-hidden'>
				{children}
				<GlobalGameUI />;
			</main>
		</div>
	);
}
