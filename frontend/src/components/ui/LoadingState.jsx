import React from 'react';
import { Loader2 } from 'lucide-react';

export const LoadingState = ({ message = "Loading..." }) => (
  <div className="flex flex-col items-center justify-center p-12 text-slate-500">
    <Loader2 className="h-8 w-8 animate-spin text-indigo-600 mb-4" />
    <p className="text-sm font-medium">{message}</p>
  </div>
);

export const Skeleton = ({ className, ...props }) => (
  <div className={`animate-pulse rounded-md bg-slate-200 ${className}`} {...props} />
);
