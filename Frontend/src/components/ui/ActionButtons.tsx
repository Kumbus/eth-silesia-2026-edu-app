'use client';

import React from 'react';
import Link from 'next/link';
import { Play, ArrowLeft, ArrowRight } from 'lucide-react';
import { Button } from '@/components/ui/Button';

export function PlayButton({ href, children, className = '' }: { href: string; children?: React.ReactNode; className?: string }) {
  return (
    <Link
      href={href}
      className={`inline-flex items-center justify-center gap-3 px-10 py-5 text-xl font-bold text-white bg-[#27AE60] rounded-2xl hover:bg-blue-400 active:translate-y-2 active:shadow-[0_0px_0_hex(#229954)] shadow-[0_8px_0_hex(#229954)] transition-all cursor-pointer ${className}`}
    >
      <Play size={28} fill="currentColor" />
      {children}
    </Link>
  );
}

export function BackButton({ onClick, disabled, children, className = '' }: { onClick?: () => void; disabled?: boolean; children?: React.ReactNode; className?: string; }) {
  const classes = `flex items-center gap-2 px-6 py-3 rounded-xl font-bold transition-all ${className} ${disabled ? 'opacity-0 pointer-events-none' : ''}`;
  return (
    <Button onClick={onClick} disabled={disabled} variant="outline" className={classes}>
      <ArrowLeft size={20} /> {children}
    </Button>
  );
}

export function NextButton({ onClick, disabled, children, className = '' }: { onClick?: () => void; disabled?: boolean; children?: React.ReactNode; className?: string; }) {
  const classes = `flex items-center gap-2 shadow-[0_4px_0_rgb(191,219,254)] active:translate-y-1 active:shadow-none ${className}`;
  return (
    <Button onClick={onClick} disabled={disabled} variant="primary" className={classes}>
      {children} <ArrowRight size={20} />
    </Button>
  );
}
