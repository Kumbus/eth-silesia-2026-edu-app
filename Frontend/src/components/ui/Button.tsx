'use client';

import React from 'react';
import clsx from 'clsx';

type ButtonVariant = 'default' | 'primary' | 'outline' | 'ghost' | 'destructive';

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  size?: 'sm' | 'md' | 'lg';
}

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = 'default', size = 'md', disabled, ...props }, ref) => {
    const base = 'inline-flex items-center justify-center font-bold rounded-xl transition-all focus:outline-none';

    const variantClass = clsx({
      default: variant === 'default' && 'bg-slate-800 text-white hover:bg-slate-700 shadow-[0_6px_0_rgb(30,41,59)]',
      primary: variant === 'primary' && 'bg-blue-500 text-white hover:bg-blue-400 shadow-[0_8px_0_rgb(37,99,235)]',
      outline: variant === 'outline' && 'bg-white border-2 border-slate-200 text-slate-700 hover:bg-slate-50',
      ghost: variant === 'ghost' && 'bg-transparent text-slate-700 hover:bg-slate-50',
      destructive: variant === 'destructive' && 'bg-red-600 text-white hover:bg-red-500 shadow-[0_6px_0_rgb(153,27,27)]',
    }[variant]);

    const sizeClass = size === 'sm' ? 'px-3 py-2 text-sm' : size === 'lg' ? 'px-10 py-5 text-lg' : 'px-8 py-3 text-base';

    return (
      <button
        ref={ref}
        className={clsx(base, variantClass, sizeClass, className, disabled && 'opacity-50 pointer-events-none')}
        disabled={disabled}
        {...props}
      />
    );
  }
);
Button.displayName = 'Button';
