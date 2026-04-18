'use client';

import React from 'react';

type ModalProps = React.PropsWithChildren<{
  className?: string;
  bgClass?: string;
  borderClass?: string;
}>;

export default function Modal({ children, className = '', bgClass = 'bg-[#1e6239]', borderClass = 'border-[16px] border-[#8C5A3C] shadow-[12px]', }: ModalProps) {
  return (
    <div className={`${bgClass} ${borderClass} ${className} rounded-3xl relative z-[1]`}>
      {children}
    </div>
  );
}
