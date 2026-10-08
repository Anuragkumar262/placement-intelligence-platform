import React from 'react';
import { cn } from '../../lib/utils';

export const Select = React.forwardRef(({ 
  className, 
  label, 
  error, 
  hint, 
  id, 
  options = [],
  ...props 
}, ref) => {
  const inputId = id || React.useId();
  const hintId = `${inputId}-hint`;
  const errorId = `${inputId}-error`;

  return (
    <div className="w-full">
      {label && (
        <label htmlFor={inputId} className="block text-sm font-medium text-slate-700 mb-1">
          {label}
        </label>
      )}
      <select
        ref={ref}
        id={inputId}
        aria-invalid={!!error}
        aria-describedby={cn(hint && hintId, error && errorId)}
        className={cn(
          "flex w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 disabled:cursor-not-allowed disabled:bg-slate-50 disabled:text-slate-500 transition-colors",
          error && "border-rose-500 focus:ring-rose-500 focus:border-rose-500",
          className
        )}
        {...props}
      >
        <option value="" disabled hidden>Select an option</option>
        {options.map((opt) => (
          <option key={opt.value} value={opt.value}>
            {opt.label}
          </option>
        ))}
      </select>
      {hint && !error && (
        <p id={hintId} className="mt-1.5 text-sm text-slate-500">{hint}</p>
      )}
      {error && (
        <p id={errorId} className="mt-1.5 text-sm text-rose-500 font-medium">{error}</p>
      )}
    </div>
  );
});

Select.displayName = "Select";
