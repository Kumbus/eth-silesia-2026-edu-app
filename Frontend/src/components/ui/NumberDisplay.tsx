'use client';

import React from 'react';

type NumberDisplayProps = {
  value?: number | string | null;
  shorten?: boolean;
  prefix?: string;
  suffix?: string;
  maxDecimalsSmall?: number; // for values < largeThreshold
  maxDecimalsLarge?: number; // for values >= largeThreshold
  largeThreshold?: number;
  minFractionDigits?: number;
  maxFractionDigits?: number;
};

function shortenNumber(n: number) {
  const abs = Math.abs(n);
  const units = [
    { value: 1e12, suffix: 'T' },
    { value: 1e9, suffix: 'B' },
    { value: 1e6, suffix: 'M' },
    { value: 1e3, suffix: 'K' },
  ];
  for (const u of units) {
    if (abs >= u.value) {
      return { num: n / u.value, suffix: u.suffix };
    }
  }
  return null;
}

export default function NumberDisplay({
  value,
  shorten = true,
  prefix = '',
  suffix = '',
  maxDecimalsSmall = 6,
  maxDecimalsLarge = 1,
  largeThreshold = 10,
  minFractionDigits,
  maxFractionDigits,
}: NumberDisplayProps) {
  if (value === null || value === undefined || value === '') return <>{prefix}—{suffix}</>;
  const n = typeof value === 'string' ? parseFloat(value) : Number(value);
  if (!isFinite(n)) return <>{prefix}—{suffix}</>;

  const abs = Math.abs(n);

  // Shorten with suffix (K/M/B/T)
  if (shorten) {
    const s = shortenNumber(n);
    if (s) {
      const decimals = abs >= largeThreshold ? maxDecimalsLarge : Math.max(0, Math.min(maxDecimalsSmall, maxDecimalsLarge));
      const formatted = s.num.toFixed(decimals).replace(/\.0+$/, '');
      return <>{prefix}{formatted}{s.suffix}{suffix}</>;
    }
  }

  // Decide decimals depending on magnitude
  const decimals = abs >= largeThreshold ? maxDecimalsLarge : maxDecimalsSmall;

  // If user provided explicit min/max fraction digits, use Intl formatting
  if (typeof minFractionDigits === 'number' || typeof maxFractionDigits === 'number') {
    const opts: Intl.NumberFormatOptions = {};
    if (typeof minFractionDigits === 'number') opts.minimumFractionDigits = minFractionDigits;
    if (typeof maxFractionDigits === 'number') opts.maximumFractionDigits = maxFractionDigits;
    return <>{prefix}{n.toLocaleString(undefined, opts)}{suffix}</>;
  }

  // Use fixed representation then split trailing zeros into sup showing count
  const full = n.toFixed(decimals);
  // Remove thousand separators for splitting
  const [intPart, decPart] = full.split('.');
  if (!decPart || decPart.replace(/0/g, '') === '') {
    // no meaningful decimal digits
    return <>{prefix}{Number(intPart).toLocaleString()}{suffix}</>;
  }
  // Trim trailing zeros from decimal part for visible portion
  let visibleDec = decPart.replace(/0+$/, '');
  const trailingZeros = decPart.slice(visibleDec.length);
  const visible = visibleDec ? `${Number(intPart).toLocaleString()}.${visibleDec}` : Number(intPart).toLocaleString();

  // Show count of trailing zeros in superscript (e.g. 3 -> ^3) instead of literal zeros
  return <>{prefix}{visible}{trailingZeros ? <sup style={{ fontVariantNumeric: 'tabular-nums' }}>{String(trailingZeros.length)}</sup> : null}{suffix}</>;
}
