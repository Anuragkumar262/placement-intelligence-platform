import React from 'react';
import { cn } from '../../lib/utils';

const variantStyles = {
  default: "bg-slate-100 text-slate-800",
  primary: "bg-indigo-100 text-indigo-800",
  secondary: "bg-violet-100 text-violet-800",
  success: "bg-emerald-100 text-emerald-800",
  warning: "bg-amber-100 text-amber-800",
  error: "bg-rose-100 text-rose-800",
  outline: "text-slate-700 border border-slate-300",
};

export const Badge = ({ className, variant = "default", children, ...props }) => {
  return (
    <span
      className={cn(
        "inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium",
        variantStyles[variant],
        className
      )}
      {...props}
    >
      {children}
    </span>
  );
};
