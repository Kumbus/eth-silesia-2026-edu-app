'use client';

import Link from 'next/link';
import React from 'react';

type Props = {
  href?: string;
  onClick?: () => void;
  title?: string;
  children: React.ReactNode;
  className?: string;
};

export default function IconWrapper({ href, onClick, title, children, className = '' }: Props) {
  const base = `inline-flex items-center justify-center w-16 h-16 rounded-full transition-transform duration-200 transform ${className}`;
  const hover = 'hover:scale-125 cursor-pointer';

  if (href) {
    return (
      <Link href={href} title={title} className={`${base} ${hover}`}>
        {children}
      </Link>
    );
  }

  return (
    <button onClick={onClick} title={title} className={`${base} ${hover}`}>
      {children}
    </button>
  );
}
